-- O WhatsApp das academias pesquisadas (07/12/2026, pedido do Breno: "é bom pelo menos ter o whatsapp de todas as
-- academias para ficar fácil o acesso"). Só entra o número que a própria academia publica como WhatsApp (o site da
-- unidade); o celular que a página não diz ser WhatsApp continua em "telefone" (botão Ligar). Só grava onde a ficha
-- ainda não tem WhatsApp.
--   Fast Tennis Cidade Jardim, Sumaré e Anália Franco: "WhatsApp: (11) …" na página da unidade (fasttennis.com.br).
--   Fast Tennis Radial Leste: o único número do site da unidade (fasttennisradialleste.com.br), um celular; o site diz
--   que a equipe responde pelo WhatsApp.
-- A PlayTennis Santana troca a central da rede pelo fixo da unidade (playtennis.com.br/academias/santana).

update public.academias a
set phone = v.phone
from (values
  ('Fast Tennis Cidade Jardim', '(11) 92562-8581'),
  ('Fast Tennis Sumaré', '(11) 96775-7115'),
  ('Fast Tennis Anália Franco', '(11) 91100-5891'),
  ('Fast Tennis Radial Leste', '(11) 94779-0348')
) as v(name, phone)
where a.name = v.name and a.source = 'custom' and a.confirmada = false and coalesce(btrim(a.phone), '') = '';

update public.academias
set telefone = '1129506871'
where name = 'PlayTennis Santana' and source = 'custom' and confirmada = false and telefone = '1128530688';
