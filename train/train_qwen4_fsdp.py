#!/usr/bin/env python3
"""
Entrenament SFT distribuït de Qwen/Qwen4-35B-A3B (BF16) per Julivert — FSDP 2 nodes.

Context (ESTAT.md §8): Qwen4-35B-A3B son 113,68 GB BF16 (55 shards). Un sol DGX
Spark (121 GB de pool UNIFICAT RAM+VRAM, GB10) NO pot amb BF16 pur: cal FSDP
full_shard repartint pes+optimizer+gradients entre els 2 nodes (2 x 121 GB = 242 GB).

Pes local: /models/Qwen4-35B-A3B (muntat o copiat a
cada node; NO el descarreguis des d'Aqui: la baixada la gestiona descarrega-qwen4.py).

============================================================
REGLA DURA — memoria unificada (incident ESTAT.md 6.4)
============================================================
El worker va morir amb packing + batch 32: 120/121 GB del pool RAM+VRAM ocupats.
Per aixo AQUEST script, per defecte:
  * NO fa packing (--packing existeix pero dona ERROR; cal revalidar-lo a part),
  * micro-batch 1-2 (mes gran = ERROR),
  * grad-accum 8, max_length 2048,
  * gradient checkpointing SEMPRE activat,
  * log de RAM (psutil) i VRAM (torch.cuda) cada --log-every passos, amb AVIS
    dur si el pool combinat passa de --mem-warn-gb (default 105 GB/node).
Llencar una variant amb batch mes gran o packing REQUEREIX OK explicit de Hugo.

Contenidor: si es corre dins Docker, llencar amb un limit conservador que deixi
marge per al sistema i NCCL, p.ex.:
    docker run --gpus all --ipc=host --network=host \
      --memory=110g --memory-swap=110g --ulimit memlock=-1 ...
(marge de ~11 GB sobre el pool de 121 GB; mes de 110g de limit no te sentit).

============================================================
ARRANC (torchrun, nnodes=2)
============================================================
Node 0:
  torchrun --nnodes=2 --node_rank=0 --nproc_per_node=1 \
      --master_addr=127.0.0.1 --master_port=29555 \
      train/train_qwen4_fsdp.py --model-path ... --dataset ... --out-dir ...
Node 1: idem amb --node_rank=1 (p. ex. amb RoCE / CX7).

Ruta alternativa: --zero3-deepspeed usa DeepSpeed ZeRO-3 (config generada a
deepspeed_zero3_qwen4.json). PROVAR PRIMER FSDP (natiu de PyTorch, sense deps
addicionals i amb full_shard equivalent a ZeRO-3); la ruta DeepSpeed es el pla B
si FSDP falla amb el MoE de 256 experts (p.e. per l'heterogeneïtat dels experts).

RESUM: --resume-from-checkpoint es OBLIGATORI si --out-dir ja te checkpoints
(checkpoint-*): sense ell el script fa ERROR DUR per no aixafar feina. Esborra o
mou --out-dir per comencar de zero.

LR recomanat entre 5e-6 i 1e-5 (fora del rang = ERROR).

--smoke-test: 2 passos, seq 256, sense guardar checkpoint — valida la malla NCCL
entre nodes abans del run real.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import sys
import time
from pathlib import Path

LR_MIN, LR_MAX = 5e-6, 1e-5
MICRO_BATCH_MAX = 2  # ESTAT.md 6.4: batch grans amb pool unificat = worker mort


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="SFT FSDP 2xGB10 per a Qwen4-35B-A3B (Julivert)")
    ap.add_argument("--model-path", required=True,
                    help="Ruta local als shards BF16 (/models/Qwen4-35B-A3B "
                         "o copia local en cada node). Ha d'existir abans de llencar.")
    ap.add_argument("--dataset", required=True, type=Path,
                    help='JSONL format build-v2: {"messages":[{role,content},...]}')
    ap.add_argument("--out-dir", required=True, type=Path)
    ap.add_argument("--lr", type=float, default=7e-6,
                    help=f"Learning rate (default 7e-6; forat dur fora de [{LR_MIN}, {LR_MAX}])")
    ap.add_argument("--epochs", type=float, default=1.0)
    ap.add_argument("--max-steps", type=int, default=-1)
    ap.add_argument("--micro-batch-size", type=int, default=1,
                    help=f"1 o 2 (max {MICRO_BATCH_MAX}) — mes gran = ERROR (incident 6.4)")
    ap.add_argument("--grad-accum", type=int, default=8)
    ap.add_argument("--max-length", type=int, default=2048)
    ap.add_argument("--packing", action="store_true",
                    help="NO suportat aqui: el packing + batch gran va tombar el worker (ESTAT.md 6.4). "
                         "Si es passa, ERROR dur.")
    ap.add_argument("--resume-from-checkpoint", type=str, default=None,
                    help="OBLIGATORI si --out-dir ja conte checkpoint-* (error dur si no es passa).")
    ap.add_argument("--save-steps", type=int, default=250)
    ap.add_argument("--save-total-limit", type=int, default=2,
                    help="Rotacio de checkpoints (2: amb 113 GB per checkpoint no en caben mes)")
    ap.add_argument("--log-every", type=int, default=5,
                    help="Cada N passos: loss + RAM lliure + VRAM (pool unificat!)")
    ap.add_argument("--mem-warn-gb", type=float, default=105.0,
                    help="LLINDAR d'avís: RAM usada + VRAM reservada per sobre = perill (pool 121 GB)")
    ap.add_argument("--warmup-ratio", type=float, default=0.03)
    ap.add_argument("--weight-decay", type=float, default=0.0)
    ap.add_argument("--zero3-deepspeed", action="store_true",
                    help="Ruta alternativa DeepSpeed ZeRO-3 en lloc de FSDP (provar FSDP primer)")
    ap.add_argument("--no-lora", action="store_true",
                    help="Desactiva LoRA (full fine-tuning; requereix >450 GB per estats AdamW)")
    ap.add_argument("--lora-r", type=int, default=32)
    ap.add_argument("--lora-alpha", type=int, default=64)
    ap.add_argument("--lora-target-modules", type=str,
                    default="q_proj,k_proj,v_proj,o_proj,gate_proj,up_proj,down_proj")
    ap.add_argument("--smoke-test", action="store_true",
                    help="2 passos amb seq 256 i sense checkpoint: valida la malla NCCL")
    ap.add_argument("--seed", type=int, default=42)
    return ap.parse_args()


def hard_checks(args: argparse.Namespace) -> None:
    """Guardies dures abans de tocar res (barates, sense GPU)."""
    if not (LR_MIN <= args.lr <= LR_MAX):
        sys.exit(f"ERROR: lr={args.lr} fora del rang segur [{LR_MIN}, {LR_MAX}] (ESTAT.md §9). "
                 "Canvia'l explicitament i amb OK de Hugo.")
    if args.packing:
        sys.exit("ERROR: packing DESACTIVAT en aquest launcher. El packing amb batch 32 va omplir "
                 "el pool unificat 121 GB i va tombar el worker (ESTAT.md 6.4). Revalidar a part "
                 "amb micro-batch<=2 i OK de Hugo.")
    if args.micro_batch_size < 1 or args.micro_batch_size > MICRO_BATCH_MAX:
        sys.exit(f"ERROR: micro-batch-size ha de ser 1-{MICRO_BATCH_MAX} (donat {args.micro_batch_size}). "
                 "Batches grans sobre pool unificat = incident 6.4.")
    if not Path(args.model_path).exists():
        sys.exit(f"ERROR: --model-path no existeix: {args.model_path}\n"
                 "El pes s'esta descarregant a /models/Qwen4-35B-A3B — "
                 "assegura't que la ruta local (o el muntatge NAS) es veu DES D'AQUEST node.")
    if not args.dataset.exists():
        sys.exit(f"ERROR: --dataset no existeix: {args.dataset}")
    # Resume obligatori si ja hi ha checkpoints (no aixafar feina en 242 GB)
    if args.out_dir.exists():
        existing = sorted(d.name for d in args.out_dir.glob("checkpoint-*") if d.is_dir())
        if existing and not args.resume_from_checkpoint and not args.smoke_test:
            sys.exit(
                "ERROR DUR: --out-dir ja conte checkpoints "
                f"({', '.join(existing[-3:])}...) i no has passat --resume-from-checkpoint.\n"
                "Reprèn amb --resume-from-checkpoint <ruta> o buida/mou --out-dir per comencar de zero.\n"
                "Aquesta guarda evita reiniciar un run de dies per un typo."
            )


def load_jsonl_messages(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as fh:
        for ln, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if "messages" not in rec or not isinstance(rec["messages"], list):
                sys.exit(f"ERROR: linia {ln} de {path} no te 'messages' (format build-v2)")
            rows.append(rec["messages"])
    if not rows:
        sys.exit(f"ERROR: dataset buit: {path}")
    return rows


def mem_snapshot() -> dict:
    """RAM del sistema i VRAM — en GB10 son el MESM pool de 121 GB: vigilar la suma."""
    snap: dict = {}
    try:
        import psutil
        vm = psutil.virtual_memory()
        snap["ram_used_gb"] = round((vm.total - vm.available) / 1e9, 1)
        snap["ram_total_gb"] = round(vm.total / 1e9, 1)
    except Exception:
        pass
    try:
        import torch
        if torch.cuda.is_available():
            snap["vram_alloc_gb"] = round(torch.cuda.memory_allocated() / 1e9, 1)
            snap["vram_reserved_gb"] = round(torch.cuda.memory_reserved() / 1e9, 1)
    except Exception:
        pass
    return snap


def log_mem(rank: int, step: int, extra: dict, warn_gb: float) -> None:
    snap = mem_snapshot()
    pool = snap.get("ram_used_gb", 0.0) + snap.get("vram_reserved_gb", 0.0)
    msg = f"[rank{rank} step {step}] " + " ".join(f"{k}={v}" for k, v in {**extra, **snap}.items())
    if pool > warn_gb:
        msg += f"  !! AVIS: pool unificat ~{pool:.0f} GB > {warn_gb} GB (limit 121). Atura si puja mes."
    print(msg, flush=True)


def build_dataset(messages: list[list[dict]], tokenizer, max_length: int):
    import torch
    from torch.utils.data import Dataset

    class SFTDataset(Dataset):
        def __init__(self) -> None:
            self.rows = []
            skipped = 0
            for msgs in messages:
                text = tokenizer.apply_chat_template(
                    msgs, tokenize=False, add_generation_prompt=False
                )
                enc = tokenizer(text, truncation=True, max_length=max_length,
                                padding=False, return_tensors=None)
                ids = enc["input_ids"]
                if len(ids) < 2:
                    skipped += 1
                    continue
                # OJO: entrena sobre tota la seqüencia (prompt+resposta) — simplificacio
                # conscient d'aquest launcher; per loss nomes-resposta caldria un collator
                # amb mask de prompt (pendent, documentat).
                self.rows.append((ids, [1] * len(ids)))
            if skipped:
                print(f"[data] {skipped} exemplars descartats (<2 tokens)", flush=True)

        def __len__(self) -> int:
            return len(self.rows)

        def __getitem__(self, i: int):
            ids, mask = self.rows[i]
            return torch.tensor(ids, dtype=torch.long), torch.tensor(mask, dtype=torch.long)

    return SFTDataset()


def collate(batch, pad_id: int):
    import torch
    maxlen = max(len(ids) for ids, _ in batch)
    input_ids, labels, attn = [], [], []
    for ids, mask in batch:
        pad = maxlen - len(ids)
        input_ids.append(ids + [pad_id] * pad)
        labels.append(ids + [-100] * pad)          # -100 = ignorat per la loss
        attn.append(mask + [0] * pad)
    return (torch.tensor(input_ids, dtype=torch.long),
            torch.tensor(labels, dtype=torch.long),
            torch.tensor(attn, dtype=torch.long))


def next_step_iterator(loader, sampler, start_epoch: int, start_batch_in_epoch: int):
    """Iterator resumible: salta els batch ja fetes de l'epoch inicial."""
    batch_in_epoch = 0
    epoch = start_epoch
    while True:
        sampler.set_epoch(epoch)
        for batch in loader:
            if epoch == start_epoch and batch_in_epoch < start_batch_in_epoch:
                batch_in_epoch += 1
                continue
            batch_in_epoch += 1
            yield epoch, batch_in_epoch, batch
        epoch += 1
        batch_in_epoch = 0


def save_checkpoint(model, optimizer, scheduler, out_dir: Path, step: int, state: dict,
                    rank: int, save_total_limit: int) -> None:
    from torch.distributed.fsdp import FullStateDictConfig, StateDictType, FullOptimStateDictConfig
    from torch.distributed.fsdp import FullyShardedDataParallel as FSDP
    import torch

    ckpt = out_dir / f"checkpoint-{step}"
    if rank == 0:
        ckpt.mkdir(parents=True, exist_ok=True)
    sd_cfg = FullStateDictConfig(offload_to_cpu=True, rank0_only=True)
    osd_cfg = FullOptimStateDictConfig(offload_to_cpu=True, rank0_only=True)
    with FSDP.state_dict_type(model, StateDictType.FULL_STATE_DICT, sd_cfg, osd_cfg):
        model_sd = model.state_dict()
        optim_sd = FSDP.optim_state_dict(model, optimizer)
    if rank == 0:
        torch.save(model_sd, ckpt / "model_world_size_2_rank_0.pt")
        torch.save(optim_sd, ckpt / "optim_world_size_2_rank_0.pt")
        (ckpt / "trainer_state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
        print(f"[ckpt] guardat {ckpt}", flush=True)
        # Rotacio: conserva els save_total_limit mes nous
        cks = sorted((d for d in out_dir.glob("checkpoint-*") if d.is_dir()),
                     key=lambda d: int(d.name.rsplit("-", 1)[1]))
        for old in cks[:-save_total_limit] if save_total_limit else []:
            shutil.rmtree(old, ignore_errors=True)
            print(f"[ckpt] rotacio: esborrat {old}", flush=True)


def maybe_resume(resume_path: str, model, optimizer, scheduler, rank: int) -> dict:
    import torch
    from torch.distributed.fsdp import FullStateDictConfig, StateDictType, FullOptimStateDictConfig
    from torch.distributed.fsdp import FullyShardedDataParallel as FSDP

    ckpt = Path(resume_path)
    state_file = ckpt / "trainer_state.json"
    state = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    model_f = ckpt / "model_world_size_2_rank_0.pt"
    optim_f = ckpt / "optim_world_size_2_rank_0.pt"
    if not model_f.exists():
        sys.exit(f"ERROR: --resume-from-checkpoint {ckpt} no conte model_world_size_2_rank_0.pt")
    sd_cfg = FullStateDictConfig(offload_to_cpu=True, rank0_only=True)
    osd_cfg = FullOptimStateDictConfig(offload_to_cpu=True, rank0_only=True)
    with FSDP.state_dict_type(model, StateDictType.FULL_STATE_DICT, sd_cfg, osd_cfg):
        model.load_state_dict(torch.load(model_f, map_location="cpu"))
        if optim_f.exists():
            model_sd = model.state_dict()
            optim_sd = torch.load(optim_f, map_location="cpu")
            optimizer.load_state_dict(
                FSDP.optim_state_dict_to_load(model, optimizer, optim_sd, model_sd))
            del model_sd, optim_sd  # alliberar RAM del pool unificat
    if scheduler is not None and "scheduler" in state:
        scheduler.load_state_dict(state["scheduler"])
    if rank == 0:
        print(f"[resume] carregat {ckpt} (global_step={state.get('global_step')})", flush=True)
    return state


def make_zero3_config(out_dir: Path) -> Path:
    """Config ZeRO-3 per a la ruta alternativa (--zero3-deepspeed)."""
    cfg = {
        "bf16": {"enabled": True},
        "zero_optimization": {
            "stage": 3,
            "overlap_comm": True,
            "contiguous_gradients": True,
            "reduce_bucket_size": "auto",
            "stage3_prefetch_bucket_size": "auto",
            "stage3_param_persistence_threshold": "auto",
            "stage3_max_live_parameters": 1e9,
            "stage3_max_reuse_distance": 1e9,
            "stage3_gather_16bit_weights_on_model_save": True,
        },
        "gradient_clipping": 1.0,
        "train_micro_batch_size_per_gpu": "auto",
        "gradient_accumulation_steps": "auto",
    }
    path = out_dir / "deepspeed_zero3_qwen4.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    return path


def main() -> None:
    args = parse_args()
    hard_checks(args)

    import torch
    import torch.distributed as dist
    from torch.distributed.fsdp import FullyShardedDataParallel as FSDP
    from torch.distributed.fsdp import MixedPrecision, ShardingStrategy
    from torch.distributed.fsdp.wrap import transformer_auto_wrap_policy
    from torch.utils.data import DataLoader, DistributedSampler
    from transformers import AutoModelForCausalLM, AutoTokenizer, get_cosine_schedule_with_warmup

    rank = int(os.environ.get("RANK", 0))
    world_size = int(os.environ.get("WORLD_SIZE", 1))
    local_rank = int(os.environ.get("LOCAL_RANK", 0))
    if world_size != 2:
        print(f"[warn] WORLD_SIZE={world_size} — aquest launcher esta calibrat per a 2 (1 GPU/node x 2 nodes)",
              flush=True)

    torch.cuda.set_device(local_rank)
    dist.init_process_group(backend="nccl")
    device = torch.device("cuda", local_rank)

    if args.smoke_test:
        args.max_steps, args.max_length, args.micro_batch_size = 2, 256, 1
        if rank == 0:
            print("[smoke] mode smoke-test: 2 passos, seq 256, sense checkpoint", flush=True)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    if rank == 0:
        (args.out_dir / "train_args.json").write_text(
            json.dumps(vars(args) | {"world_size": world_size},
                       default=str, indent=2), encoding="utf-8")

    # --- tokenizer + dataset ---
    tokenizer = AutoTokenizer.from_pretrained(args.model_path)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    messages = load_jsonl_messages(args.dataset)
    dataset = build_dataset(messages, tokenizer, args.max_length)
    sampler = DistributedSampler(dataset, num_replicas=world_size, rank=rank,
                                 shuffle=True, seed=args.seed, drop_last=True)
    loader = DataLoader(dataset, batch_size=args.micro_batch_size, sampler=sampler,
                        collate_fn=lambda b: collate(b, tokenizer.pad_token_id))

    # --- model: BF16 a CPU, despres FSDP full_shard a la GPU ---
    if rank == 0:
        print(f"[model] carregant BF16 des de {args.model_path} (113,68 GB, triga)", flush=True)
    t0 = time.time()
    model = AutoModelForCausalLM.from_pretrained(
        args.model_path, torch_dtype=torch.bfloat16, trust_remote_code=True)
    model.gradient_checkpointing_enable()   # SEMPRE actiu (pool unificat)
    model.config.use_cache = False
    if not args.no_lora:
        from peft import LoraConfig, get_peft_model  # type: ignore
        targets = [m.strip() for m in args.lora_target_modules.split(",") if m.strip()]
        lora_cfg = LoraConfig(
            r=args.lora_r,
            lora_alpha=args.lora_alpha,
            target_modules=targets,
            lora_dropout=0.0,
            bias="none",
            task_type="CAUSAL_LM",
        )
        model = get_peft_model(model, lora_cfg)
        if rank == 0:
            model.print_trainable_parameters()
    if rank == 0:
        print(f"[model] carregat en {time.time()-t0:.0f}s", flush=True)

    if args.zero3_deepspeed:
        cfg_path = make_zero3_config(args.out_dir)
        if rank == 0:
            print(f"[deepspeed] config ZeRO-3 escrita a {cfg_path} — nota: aquesta ruta espera "
                  "ser llencada via `deepspeed` o HF Trainer; amb FSDP natiu es cobreix el mateix. "
                  "PROVAR FSDP PRIMER.", flush=True)
        # La ruta DeepSpeed completa requereix el engine; es deixa com a avís explícit
        # per no mantenir dues implementacions sense validar (provar FSDP primer).
        sys.exit("ERROR: --zero3-deepspeed es una ruta ALTERNATIVA documentada (config escrita a "
                 f"{cfg_path}); el bucle d'aquest script nomes implementa FSDP. Si FSDP falla, "
                 "portar aquest bucle a deepspeed.initialize() en una següent iteració.")

    try:
        # Auto-wrap per blocs transformer: agafa les classes de decoder layer del model
        from transformers.modeling_utils import PreTrainedModel
        layer_cls = set()
        for mod in model.modules():
            cls_name = type(mod).__name__
            if cls_name.endswith(("DecoderLayer", "TransformerBlock", "MoeBlock")) or \
               (cls_name.endswith("Layer") and "Decoder" in cls_name):
                layer_cls.add(type(mod))
        if not layer_cls:
            layer_cls = {type(model.layers[0])} if hasattr(model, "layers") else {PreTrainedModel}
    except Exception as e:  # pragma: no cover
        sys.exit(f"ERROR detectant blocs per auto-wrap FSDP: {e}")

    mp = MixedPrecision(param_dtype=torch.bfloat16, reduce_dtype=torch.bfloat16,
                        buffer_dtype=torch.bfloat16)
    model = FSDP(
        model,
        sharding_strategy=ShardingStrategy.FULL_SHARD,
        auto_wrap_policy=transformer_auto_wrap_policy,
        transformer_layer_cls_to_wrap=layer_cls,
        mixed_precision=mp,
        device_id=local_rank,
        limit_all_gathers=True,
        use_orig_params=True,
    )
    if rank == 0:
        print(f"[fsdp] full_shard sobre {len(layer_cls)} classes de bloc", flush=True)

    trainable_params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(trainable_params, lr=args.lr, weight_decay=args.weight_decay)
    bs_eff = args.micro_batch_size * args.grad_accum * world_size
    steps_per_epoch = max(1, math.ceil(len(dataset) / bs_eff))
    total_steps = args.max_steps if args.max_steps and args.max_steps > 0 \
        else max(1, int(steps_per_epoch * args.epochs))
    scheduler = get_cosine_schedule_with_warmup(
        optimizer, num_warmup_steps=max(1, int(args.warmup_ratio * total_steps)),
        num_training_steps=total_steps)

    state = {"global_step": 0, "epoch": 0, "batch_in_epoch": 0}
    if args.resume_from_checkpoint:
        state = maybe_resume(args.resume_from_checkpoint, model, optimizer, scheduler, rank)
    start_step = state.get("global_step", 0)
    start_epoch = state.get("epoch", 0)
    start_batch = state.get("batch_in_epoch", 0)

    model.train()
    step = start_step
    it = next_step_iterator(loader, sampler, start_epoch, start_batch)
    accum_loss, accum_n, t_step = 0.0, 0, time.time()
    while step < total_steps:
        optimizer.zero_grad(set_to_none=True)
        for _ in range(args.grad_accum):
            epoch, batch_in_epoch, (input_ids, labels, attn) = next(it)
            input_ids = input_ids.to(device)
            labels = labels.to(device)
            attn = attn.to(device)
            out = model(input_ids=input_ids, attention_mask=attn, labels=labels)
            (out.loss / args.grad_accum).backward()
            accum_loss += float(out.loss.detach())
            accum_n += 1
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        scheduler.step()
        step += 1
        if step % args.log_every == 0 or step == total_steps:
            sps = (step - start_step) / max(1e-9, time.time() - t_step)
            log_mem(rank, step, {
                "loss": round(accum_loss / max(1, accum_n), 4),
                "lr": f"{scheduler.get_last_lr()[0]:.2e}",
                "steps/s": round(sps, 3),
                "total_steps": total_steps,
            }, args.mem_warn_gb)
            accum_loss, accum_n = 0.0, 0
        if not args.smoke_test and args.save_steps > 0 and step % args.save_steps == 0:
            save_checkpoint(model, optimizer, scheduler, args.out_dir, step,
                            {"global_step": step, "epoch": epoch, "batch_in_epoch": batch_in_epoch,
                             "scheduler": scheduler.state_dict(), "lr": args.lr},
                            rank, args.save_total_limit)

    if not args.smoke_test:
        save_checkpoint(model, optimizer, scheduler, args.out_dir, step,
                        {"global_step": step, "epoch": epoch, "batch_in_epoch": batch_in_epoch,
                         "scheduler": scheduler.state_dict(), "lr": args.lr, "final": True},
                        rank, args.save_total_limit)
    dist.barrier()
    dist.destroy_process_group()
    if rank == 0:
        print("[fi] entrenament completat", flush=True)


if __name__ == "__main__":
    main()
