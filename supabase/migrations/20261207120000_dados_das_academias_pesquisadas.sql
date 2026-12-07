-- Comodidades, quadras e produtos das academias pesquisadas em 04/12 (07/12/2026, pedido do Breno: "tente preencher
-- todos os dados com os produtos comodidades tipo de quadra em todas as academias que foram adicionadas").
--
-- Só o que a própria academia publica (o site da rede ou da unidade) ou informa no Wellhub e na TotalPass. Sem
-- preço: o site da Fast Tennis mostra valores só da unidade de Belo Horizonte, então o catálogo fica "Sob consulta".
-- Fora, por não dar para afirmar: o estacionamento que as páginas chamam de "próprio" sem dizer se é grátis ou pago
-- (o site só tem os dois chips); o piso da Fast Tennis Saúde (saibro numa página, quadra rápida na outra).
-- "App de assinatura fitness" só onde a academia está no Wellhub e na TotalPass.
--
-- Saem duas fichas da pesquisa de 04/12 (só no banco de teste; os SQL de 04/12 já não as inserem no banco real):
-- a Arena Ace (o Wellhub e o Gympass listam só beach tennis, futevôlei e vôlei, nada de tênis) e a Fast Tennis
-- Monte Pascal (o site da rede dá Rua Monte Pascal, 32 numa página e Rua Acemista, 32 na outra).
-- Só atualiza a ficha cadastrada pela pesquisa e ainda não assumida pela academia (source 'custom' e sem o selo).

delete from public.academias
where name in ('Arena Ace', 'Fast Tennis Monte Pascal') and source = 'custom' and confirmada = false
  and created_at >= '2026-12-04';

-- O catálogo da Fast Tennis: aula em grupo, sob consulta (a página de planos da rede: "aulas em grupo").
update public.academias a
set amenities = coalesce(v.amenities::jsonb, a.amenities),
    pisos = coalesce(v.pisos::jsonb, a.pisos),
    cobertura = coalesce(v.cobertura::jsonb, a.cobertura),
    quadras = coalesce(v.quadras::jsonb, a.quadras),
    modalidades = coalesce(v.modalidades::jsonb, a.modalidades),
    catalogo = coalesce(v.catalogo::jsonb, a.catalogo),
    horario = coalesce(v.horario::jsonb, a.horario)
from (values
  -- Wellhub, TotalPass e Gympass.
  ('Grand Slam Tennis Academy', '["assinatura_fitness"]', null, null, null, null, null, null),
  -- Wellhub e TotalPass.
  ('EZ Tennis', '["assinatura_fitness"]', null, null, null, null, null, null),
  -- Wellhub: lanchonete, vestiário e loja (e estacionamento, sem dizer se é grátis); Wellhub e TotalPass.
  ('PlayTennis Santana', '["vestiario", "lanchonete", "loja", "assinatura_fitness"]', null, null, null, null, null, null),
  -- Wellhub: 2 quadras de saibro cobertas e 1 rápida descoberta; Wellhub e TotalPass.
  ('PlayTennis Ipiranga', '["assinatura_fitness"]', '["saibro", "rapida"]', '["coberta", "descoberta"]',
   '{"saibro_coberta": 2, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 1}', null, null, null),
  -- TotalPass e Wellhub: vestiário, loja, Wi-Fi, bebedouro, banheiro acessível e espaço para cadeira de rodas; aulas em
  -- grupo de até 4 pessoas por nível. O estacionamento aparece grátis e pago na mesma página: fica de fora.
  ('Open Quadra de Tênis', '["vestiario", "loja", "wifi", "agua", "acessibilidade", "assinatura_fitness"]',
   null, null, null, '["aulas_proprias"]', '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Fast Tennis (página de cada unidade).
  ('Fast Tennis Interlagos', '["vestiario"]', null, null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  ('Fast Tennis Alto de Pinheiros', null, null, null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Site da unidade: aulas de segunda a sexta das 6h às 22h e aos sábados das 7h às 16h.
  ('Fast Tennis Radial Leste', null, null, null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "16:00", "fechado": false}, "domingo": {"de": "", "ate": "", "fechado": true}}'),
  ('Fast Tennis Cantareira', null, null, null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Duas quadras rápidas e vestiário.
  ('Fast Tennis Santana', '["vestiario"]', '["rapida"]', null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Uma quadra rápida, também para locação; não precisa levar equipamento.
  ('Fast Tennis Anália Franco', '["raquete"]', '["rapida"]', null, null, '["aulas_proprias", "locacao"]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}]', null),
  ('Fast Tennis Mooca', null, '["saibro"]', null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Duas quadras rápidas e duas de saibro.
  ('Fast Tennis Lapa', null, '["saibro", "rapida"]', null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Uma quadra rápida; equipamento incluso.
  ('Fast Tennis Sumaré', '["raquete"]', '["rapida"]', null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Uma quadra de saibro, vestiário e lounge; equipamento incluso.
  ('Fast Tennis Morumbi', '["vestiario", "raquete"]', null, null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Saibro; raquete e bolas na unidade.
  ('Fast Tennis Cidade Jardim', '["raquete"]', '["saibro"]', null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Saibro e uma quadra rápida coberta para as aulas das crianças a partir de 3 anos.
  ('Fast Tennis Vila Olímpia', null, null, '["coberta"]', null, null,
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "grupo", "publico": "crianca", "idadeDe": 3, "cobranca": "", "preco": ""}]', null),
  ('Fast Tennis Brooklin', null, null, null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Duas quadras rápidas.
  ('Fast Tennis Campo Belo', null, '["rapida"]', null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Uma quadra de saibro para adultos.
  ('Fast Tennis Santo Amaro', null, '["saibro"]', null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  ('Fast Tennis Alto da Boa Vista', null, null, null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  ('Fast Tennis Moema', null, null, null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- As páginas divergem no piso: sai o "rápida" de 04/12.
  ('Fast Tennis Saúde', null, '[]', null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Saibro, vestiário completo.
  ('Fast Tennis Ypiranga', '["vestiario"]', null, null, null, null, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', null),
  -- Duas quadras de saibro cobertas, uma para adultos e outra para crianças.
  ('Fast Tennis Alto do Ipiranga', null, null, null, null, null,
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "grupo", "publico": "crianca", "cobranca": "", "preco": ""}]', null)
) as v(name, amenities, pisos, cobertura, quadras, modalidades, catalogo, horario)
where a.name = v.name and a.source = 'custom' and a.confirmada = false;
