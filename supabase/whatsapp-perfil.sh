#!/usr/bin/env bash
# O perfil do número que manda os códigos (+55 11 93333-4613), pela API da Meta (30/11/2026: o Gerenciador do
# WhatsApp respondia só "Couldn't save changes"). Lê o perfil de agora, grava o de divulgacao/whatsapp-perfil.json
# (Sobre, Descrição, e-mail, sites e categoria) e mostra a resposta da Meta, com o motivo quando ela recusa. A foto
# continua pelo Gerenciador. Quem chama é o GitHub (Actions › Banco de dados › Run workflow, com "Gravar o perfil
# do número do WhatsApp" marcado), com os segredos WHATSAPP_TOKEN e WHATSAPP_NUMERO_ID.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${WHATSAPP_TOKEN:?falta o segredo WHATSAPP_TOKEN}" "${WHATSAPP_NUMERO_ID:?falta o segredo WHATSAPP_NUMERO_ID}"
versao="${WHATSAPP_VERSAO:-v23.0}"
url="https://graph.facebook.com/$versao/$WHATSAPP_NUMERO_ID/whatsapp_business_profile"
mostra() {
  RESPOSTA="$1" python3 - <<'PY2'
import json, os, sys
try: d = json.loads(os.environ.get("RESPOSTA") or "{}")
except Exception: print("A Meta respondeu algo inesperado: " + (os.environ.get("RESPOSTA") or "")[:300]); sys.exit(1)
if d.get("error"):
    e = d["error"]
    partes = [f"A Meta recusou: {e.get('message')} (erro {e.get('code')}" + (f"/{e.get('error_subcode')}" if e.get("error_subcode") else "") + ")"]
    if isinstance(e.get("error_data"), dict) and e["error_data"].get("details"): partes.append(e["error_data"]["details"])
    if e.get("error_user_title"): partes.append(e["error_user_title"])
    if e.get("error_user_msg"): partes.append(e["error_user_msg"])
    print(" — ".join(partes)); sys.exit(1)
p = (d.get("data") or [d])[0]
for k in ("about", "description", "email", "websites", "vertical", "profile_picture_url", "success"):
    if k in p: print(f" {k}: " + ("(foto definida)" if k == "profile_picture_url" else str(p[k]).replace(chr(10), " / ")[:300]))
PY2
}
consulta() { curl -sS -m 20 -G "$url" -H "Authorization: Bearer $WHATSAPP_TOKEN" --data-urlencode "fields=about,description,email,websites,vertical,profile_picture_url" || echo '{}'; }
echo "Perfil de agora:"
mostra "$(consulta)" || true
echo "Gravando o perfil de divulgacao/whatsapp-perfil.json…"
mostra "$(curl -sS -m 20 -X POST "$url" -H "Authorization: Bearer $WHATSAPP_TOKEN" -H "Content-Type: application/json" \
  --data @divulgacao/whatsapp-perfil.json || echo '{}')"
echo "Perfil depois:"
mostra "$(consulta)"
