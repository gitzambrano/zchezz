#!/usr/bin/env bash
# run_train_colab.sh — Pipeline oficial de Fine-Tuning NNUE no Google Colab
#
# O perfil padrão vem do resolvedor do repositório.
# Toda configuração pode ser sobrescrita via variáveis de ambiente ou flags.
# DRY_RUN=1 ou --show-config apenas exibe a configuração sem alterar estado.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

# ============================ CONFIGURAÇÃO ============================
PROFILE="${PROFILE:-}"
EPOCHS="${EPOCHS:-100}"                            # Épocas de fine-tuning (padrão 100)
LR="${LR:-1e-5}"                                   # Learning rate inicial de fine-tuning (10^-5)
ETA_MIN="${ETA_MIN:-1e-7}"                         # Learning rate final via CosineAnnealing (10^-7)
K="${K:-0.1}"                                      # Peso WDL; K<1 em shards .bin usa o target denso por jogo
                                                   # (train/dataset.py: dense_lookahead_target_indexed)
BATCH_SIZE="${BATCH_SIZE:-0}"                      # 0 = auto por arquitetura (16384 NNU3, 65536 NNU4/NNU5)
DEVICE="${DEVICE:-auto}"                           # auto | cuda | cpu
DRIVE_DIR="${DRIVE_DIR:-}"
TRAINING_SHA256_FILE="${TRAINING_SHA256_FILE:-}"
DRY_RUN="${DRY_RUN:-0}"
# Suporte a flags CLI opcionais
while [[ $# -gt 0 ]]; do
    case "$1" in
        --show-config|-s) DRY_RUN=1; shift ;;
        --profile|-p) PROFILE="$2"; shift 2 ;;
        --epochs|-e) EPOCHS="$2"; shift 2 ;;
        --lr) LR="$2"; shift 2 ;;
        --eta-min) ETA_MIN="$2"; shift 2 ;;
        --k) K="$2"; shift 2 ;;
        --batch-size|-b) BATCH_SIZE="$2"; shift 2 ;;
        --device|-d) DEVICE="$2"; shift 2 ;;
        *) echo "AVISO: Argumento desconhecido ignorado: $1" >&2; shift ;;
    esac
done
PYTHON_BIN="${PYTHON_BIN:-python}"
PROFILE="$("${PYTHON_BIN}" "${SCRIPT_DIR}/profile.py" "${PROFILE}")"

CHECKPOINTS_DRIVE_DIR="${CHECKPOINTS_DRIVE_DIR:-/content/drive/MyDrive/zchezz_checkpoints/${PROFILE}}"

case "${PROFILE}" in
    v3*|v5*|v6*) ;;
    *) echo "ERRO: Perfil não suportado: ${PROFILE}." >&2; exit 1 ;;
esac

if [[ "${BATCH_SIZE}" -le 0 ]]; then
    if [[ "${PROFILE}" == v3* ]]; then
        ACTUAL_BATCH_SIZE=16384
    else
        ACTUAL_BATCH_SIZE=65536
    fi
else
    ACTUAL_BATCH_SIZE="${BATCH_SIZE}"
fi

GIT_COMMIT=$(git -C "${REPO_ROOT}" rev-parse HEAD 2>/dev/null || echo "unknown")
CPU_MODEL=$(lscpu 2>/dev/null | grep "Model name:" | sed -E 's/Model name:\s+//' || echo "Unknown CPU")
GPU_INFO=$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>/dev/null || echo "Sem GPU dedicada (CPU mode)")

echo "=========================================================="
echo " Zchezz NNUE Training & Fine-Tuning Runner (Colab)"
echo "=========================================================="
echo " Perfil:           ${PROFILE}"
echo " Épocas:           ${EPOCHS}"
echo " Learning Rate:    ${LR} -> ${ETA_MIN} (Cosine Annealing)"
echo " Target Blend (K): ${K} (WDL weight; search lookahead ativo)"
echo " Batch Size:       ${ACTUAL_BATCH_SIZE}"
echo " Dispositivo:      ${DEVICE}"
echo " Diretório de entrada: ${DRIVE_DIR}"
echo " Lista SHA-256:    ${TRAINING_SHA256_FILE}"
echo " Drive Checkpoints:${CHECKPOINTS_DRIVE_DIR}"
echo " Git Commit:       ${GIT_COMMIT}"
echo " CPU:              ${CPU_MODEL}"
echo " Acelerador GPU:   ${GPU_INFO}"
echo " Modo Dry-Run:     ${DRY_RUN}"
echo "=========================================================="

if [[ "${DRY_RUN}" == "1" ]]; then
    echo "[DRY-RUN] Configuração exibida com sucesso. Nenhuma ação executada."
    exit 0
fi

# Verify the complete shard inventory before the semantic audit.
if [[ -z "${DRIVE_DIR}" || ! -d "${DRIVE_DIR}" || ! -f "${TRAINING_SHA256_FILE}" ]]; then
    echo "Set DRIVE_DIR and TRAINING_SHA256_FILE to the approved input directory and checksum list." >&2
    exit 1
fi
DRIVE_DIR="$(cd -- "${DRIVE_DIR}" && pwd -P)"
case "${DRIVE_DIR}/" in
    */_*/|*,*|*\**|*\?*|*\[*) echo "Select a dataset outside quarantine with a path that the trainer can read." >&2; exit 1 ;;
esac
TRAINING_SHA256_FILE="$(realpath -- "${TRAINING_SHA256_FILE}")"
if ! (
    cd -- "${DRIVE_DIR}"
    shopt -s nullglob
    shards=(*.bin)
    (("${#shards[@]}" > 0)) || exit 1
    for shard in "${shards[@]}"; do
        [[ -f "${shard}" && ! -L "${shard}" ]] || exit 1
    done
    actual="$(sha256sum -- "${shards[@]}" | LC_ALL=C sort)" || exit 1
    LC_ALL=C sort -- "${TRAINING_SHA256_FILE}" | cmp -s - <(printf '%s\n' "${actual}")
); then
    echo "The shard inventory differs from the approved checksum list." >&2
    exit 1
fi

"${PYTHON_BIN}" "${REPO_ROOT}/train/labeling/audit_datasets.py" \
    --data-root "$(dirname -- "${DRIVE_DIR}")" --dataset "$(basename -- "${DRIVE_DIR}")"

# 3. Persistência atômica de checkpoints no Google Drive
echo "[1/3] Configurando espelhamento de checkpoints no Google Drive..."
if [[ -d "/content/drive/MyDrive" ]]; then
    mkdir -p "${CHECKPOINTS_DRIVE_DIR}"
    CKPT_LOCAL="${REPO_ROOT}/checkpoints/${PROFILE}"
    mkdir -p "$(dirname "${CKPT_LOCAL}")"
    if [[ -d "${CKPT_LOCAL}" && ! -L "${CKPT_LOCAL}" ]]; then
        # Copia checkpoints existentes para o drive se ainda não existirem
        cp -rn "${CKPT_LOCAL}"/* "${CHECKPOINTS_DRIVE_DIR}"/ 2>/dev/null || true
        rm -rf "${CKPT_LOCAL}"
    fi
    if [[ ! -L "${CKPT_LOCAL}" ]]; then
        ln -sf "${CHECKPOINTS_DRIVE_DIR}" "${CKPT_LOCAL}"
        echo "  Link simbólico criado: ${CKPT_LOCAL} -> ${CHECKPOINTS_DRIVE_DIR}"
    fi
fi

# 4. Disparo do treinamento oficial
echo "[2/3] Iniciando treinamento via train/run.py..."
"${PYTHON_BIN}" "${REPO_ROOT}/train/run.py" \
    --profile "${PROFILE}" \
    --source "kind=bin,path=${DRIVE_DIR}/*.bin,k=${K}" \
    --epochs "${EPOCHS}" \
    --lr "${LR}" \
    --transfer-lr "${LR}" \
    --eta-min "${ETA_MIN}" \
    --batch-size "${ACTUAL_BATCH_SIZE}" \
    --device "${DEVICE}"

# 5. Exportação e empacotamento dos pesos finais
echo "[3/3] Exportando pesos binários pós-treinamento..."
"${PYTHON_BIN}" "${REPO_ROOT}/train/export.py" --profile "${PROFILE}"

# Se o Google Drive estiver montado, copia os pesos finais para o Drive
if [[ -d "${CHECKPOINTS_DRIVE_DIR}" ]]; then
    cp -f "${REPO_ROOT}/engine/c/zchezz_${PROFILE}/nnue_weights.bin" "${CHECKPOINTS_DRIVE_DIR}/nnue_weights.bin"
    echo "  Pesos finais salvos no Drive: ${CHECKPOINTS_DRIVE_DIR}/nnue_weights.bin"
fi

echo "=========================================================="
echo " Treinamento do perfil ${PROFILE} concluído com sucesso!"
echo "=========================================================="
