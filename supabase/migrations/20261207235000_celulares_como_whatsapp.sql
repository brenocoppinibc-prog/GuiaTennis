-- Os celulares das academias pesquisadas viram WhatsApp (07/12/2026, Breno: "pode colocar os celulares como WhatsApp").
-- São celulares que a própria academia publica (o site da unidade, o site da academia ou o TotalPass) sem dizer se
-- são WhatsApp; o Breno aprovou tratar como WhatsApp. O "telefone" fica como está (o botão Ligar continua).
-- Só grava onde a ficha ainda não tem WhatsApp.
--   Master Tênis: (11) 99636-8291 na página de contato (mastertenis.com.br/contato).
--   PlayTennis Santana, Ipiranga e Anália Franco: o celular da página de cada unidade (playtennis.com.br/academias).
--   PlayTennis Nova Ipiranga e Aclimação, Open Quadra de Tênis, Aero Tênis Congonhas e Arena Ace: o celular que já
--   estava em "telefone" (ver 20261204150000, 20261207150000 e 20261207180000).

update public.academias a
set phone = v.phone
from (values
  ('Master Tênis', '(11) 99636-8291'),
  ('PlayTennis Santana', '(11) 91333-8431'),
  ('PlayTennis Ipiranga', '(11) 97235-9500'),
  ('PlayTennis Anália Franco', '(11) 96337-0000'),
  ('PlayTennis Nova Ipiranga', '(11) 99318-1833'),
  ('PlayTennis Aclimação', '(11) 91772-9330'),
  ('Open Quadra de Tênis', '(11) 99720-0697'),
  ('Aero Tênis Congonhas', '(11) 94007-5961'),
  ('Arena Ace', '(11) 91095-8887')
) as v(name, phone)
where a.name = v.name and a.source = 'custom' and a.confirmada = false and coalesce(btrim(a.phone), '') = '';
