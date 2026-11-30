#!/usr/bin/env bash
# Envio de teste do código pelo WhatsApp (pedido do Breno em 30/11/2026: "faça um envio de teste na mensagem do
# código no WhatsApp"). Manda o modelo do código (whatsapp_configuracao.modelo, "codigo_guiatennis") com um código
# qualquer de 6 números para o número de teste (segredo WHATSAPP_NUMERO_DE_TESTE) e mostra a resposta da Meta, com o
# que fazer quando ela recusa. Não mexe em academia nem em conta. Quem chama é o GitHub (Actions › Banco de dados ›
# Run workflow, com "Envio de teste do código pelo WhatsApp" marcado), mas roda igual à mão:
#
#   BANCO_URL='postgresql://…' bash supabase/whatsapp-teste.sh teste
set -euo pipefail
cd "$(dirname "$0")/.."
destino="${1:-teste}"
: "${BANCO_URL:?falta BANCO_URL}"
BANCO_URL="$(printf '%s' "$BANCO_URL" | tr -d '\r\n' | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
q() { psql "$BANCO_URL" -X -q -At -v ON_ERROR_STOP=1 "$@"; }

echo "Banco: $destino"
q <<'SQL'
select 'ID do número da Meta: ' || case when coalesce(numero_id, '') <> '' then 'informado' else 'FALTA (segredo WHATSAPP_NUMERO_ID)' end
  || E'\nToken da Meta: ' || case when public.token_do_whatsapp() is not null then 'guardado' else 'FALTA (segredo WHATSAPP_TOKEN)' end
  || E'\nEnvio pelo banco (pg_net): ' || case when to_regprocedure('net.http_post(text,jsonb,jsonb,jsonb,integer)') is not null then 'ligado' else 'FALTA (Database › Extensions › pg_net)' end
  || E'\nModelo: ' || modelo || ' (' || idioma || ', API ' || versao || ')'
  || E'\nNúmero de teste: ' || coalesce('terminado em ' || right(public.numero_do_whatsapp(numero_de_teste), 4), 'FALTA (segredo WHATSAPP_NUMERO_DE_TESTE)')
from public.whatsapp_configuracao where id;
SQL
pronto="$(q <<'SQL'
select coalesce(numero_id, '') <> '' and public.token_do_whatsapp() is not null
   and to_regprocedure('net.http_post(text,jsonb,jsonb,jsonb,integer)') is not null
   and public.numero_do_whatsapp(numero_de_teste) is not null
from public.whatsapp_configuracao where id;
SQL
)"
if [ "$pronto" != t ]; then
  echo "::error::Falta configuração (acima). Nada foi mandado."
  exit 1
fi

# O mesmo corpo do código da disputa (codigo_pelo_whatsapp): o código no texto e no botão "Copiar código".
id="$(q <<'SQL'
insert into public.whatsapp_a_enviar (para, origem, corpo)
select x.n, 'teste', jsonb_build_object(
    'messaging_product', 'whatsapp', 'recipient_type', 'individual', 'to', x.n, 'type', 'template',
    'template', jsonb_build_object('name', c.modelo, 'language', jsonb_build_object('code', c.idioma),
      'components', jsonb_build_array(
        jsonb_build_object('type', 'body', 'parameters', jsonb_build_array(jsonb_build_object('type', 'text', 'text', x.k))),
        jsonb_build_object('type', 'button', 'sub_type', 'url', 'index', '0', 'parameters',
          jsonb_build_array(jsonb_build_object('type', 'text', 'text', x.k))))))
from public.whatsapp_configuracao c,
     lateral (select public.numero_do_whatsapp(c.numero_de_teste) as n, lpad((floor(random() * 1000000))::int::text, 6, '0') as k) x
where c.id
returning id;
SQL
)"
q -c "select public.enviar_whatsapps()" >/dev/null
echo "Mensagem de teste pedida à Meta. Esperando a resposta…"

resposta=""
for _ in $(seq 1 20); do
  sleep 2
  resposta="$(q -v id="$id" <<'SQL'
-- Um campo por posição, separados pelo caractere 31 (os vazios continuam no lugar).
select concat_ws(chr(31), coalesce(h.status_code::text, ''),
         coalesce(j -> 'messages' -> 0 ->> 'message_status', ''),
         coalesce(j -> 'error' ->> 'code', ''),
         coalesce(replace(j -> 'error' ->> 'message', chr(10), ' '), ''),
         coalesce(replace(j -> 'error' -> 'error_data' ->> 'details', chr(10), ' '), ''),
         coalesce(replace(h.error_msg, chr(10), ' '), ''), case when h.timed_out then 'demorou demais' else '' end)
from public.whatsapp_a_enviar w
join net._http_response h on h.id = w.pedido_id
cross join lateral (select case when coalesce(h.content, '') like '{%' then h.content::jsonb end as j) x
where w.id = :'id';
SQL
)"
  [ -n "$resposta" ] && break
done
# Anota o resultado na fila (o Admin mostra o último envio e o último erro).
q -c "select public.enviar_whatsapps()" >/dev/null || true

if [ -z "$resposta" ]; then
  echo "::error::A Meta não respondeu em 40 segundos. Rode de novo em alguns minutos."
  exit 1
fi
IFS=$'\x1f' read -r status situacao codigo mensagem detalhes erro_rede tempo <<<"$resposta"
if [ "${status:-0}" -ge 200 ] && [ "${status:-0}" -lt 300 ]; then
  case "$situacao" in held_for_quality_assessment) situacao="em análise de qualidade pela Meta" ;; paused) situacao="pausada pela Meta" ;; *) situacao="aceita" ;; esac
  echo "Meta respondeu $status: mensagem $situacao. Confira o WhatsApp do número de teste."
  exit 0
fi
echo "Meta respondeu ${status:-sem código}${codigo:+ (erro $codigo)}: ${mensagem:-$erro_rede}${detalhes:+ — $detalhes}${tempo:+ ($tempo)}"
case "$codigo" in
  132001) echo "O que fazer: o modelo ainda não existe ou não foi aprovado com esse nome e idioma. No Gerenciador do WhatsApp (conta \"GuiaTenni\"), crie ou espere a aprovação do modelo de Autenticação \"codigo_guiatennis\" em Português (BR), com o botão \"Copiar código\"." ;;
  131042) echo "O que fazer: falta a forma de pagamento da conta do WhatsApp. Business Settings › Pagamentos (conta \"GuiaTenni\"): adicione o cartão." ;;
  190) echo "O que fazer: o token da Meta venceu ou foi trocado. Gere um token permanente do usuário do sistema e troque o segredo WHATSAPP_TOKEN no GitHub; depois rode o \"Banco de dados\"." ;;
  131030) echo "O que fazer: o número de teste não está na lista de destinatários permitidos do app. Adicione o número em WhatsApp › Configuração da API, ou termine a verificação da empresa." ;;
  133010) echo "O que fazer: o número da Meta (WHATSAPP_NUMERO_ID) não está registrado na API. Registre o número no Gerenciador do WhatsApp." ;;
  131031|368) echo "O que fazer: a conta do WhatsApp foi bloqueada ou restringida pela Meta. Veja a Central de Segurança da conta \"GuiaTenni\"." ;;
  132000|132012|100) echo "O que fazer: o modelo aprovado tem outros campos. Ele precisa ser de Autenticação, com o código no texto e o botão \"Copiar código\"." ;;
esac
exit 1
