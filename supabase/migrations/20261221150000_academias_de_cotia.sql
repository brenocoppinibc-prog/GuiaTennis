-- Duas academias de Cotia (21/12/2026; o Breno mandou os prints do Instagram e da busca e disse "pode adicionar").
-- Mesmas regras dos SQL de pesquisa: sem foto, publicada sem o selo de confirmada, o insert roda sem usuário e não
-- dispara código nem pedido; não entra nome que já existe (comparação sem acento). Sem ponto no mapa: o admin localiza
-- na primeira visita.
--
-- Saibro 21 - Gueiros Tennis: Estrada Municipal Walter Steuer, 853, Chácara Pavoeiro (Granja Viana), Cotia, CEP
--   06710-500; WhatsApp (11) 97133-1579; Instagram @gueirostennis_saibro21; 3 quadras de tênis de saibro e 2 de beach
--   tennis, aulas, locação, ranking e torneios (página da academia, LetzPlay e o cadastro da empresa). Horário de fora:
--   no fim de semana, a página e o Instagram divergem.
-- Academia Santana Tênis: Rua Recanto Sudeste, 680, Cotia, CEP 06701-275; (11) 99491-8473; Instagram
--   @academiasantanatenis; 2 quadras de saibro e 1 de beach tennis, vestiário, aulas e locação (Instagram e Facebook
--   da academia). A cobertura das quadras não é informada: fica sem a contagem.

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, 'Cotia', v.endereco, null, null, v.phone, null, v.instagram, '',
  '["aulas_proprias", "locacao"]'::jsonb, '["saibro"]'::jsonb, '[]'::jsonb, '{}'::jsonb, v.amenities::jsonb,
  '[{"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}]'::jsonb,
  '{}'::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  ('Saibro 21 - Gueiros Tennis', 'Estrada Municipal Walter Steuer', '853', 'Chácara Pavoeiro',
   'Estrada Municipal Walter Steuer, 853 - Chácara Pavoeiro, Cotia - 06710-500', '(11) 97133-1579',
   '@gueirostennis_saibro21', '[]'),
  ('Academia Santana Tênis', 'Rua Recanto Sudeste', '680', '',
   'Rua Recanto Sudeste, 680, Cotia - 06701-275', '(11) 99491-8473', '@academiasantanatenis', '["vestiario"]')
) as v(name, address, numero, bairro, endereco, phone, instagram, amenities)
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
      = translate(lower(btrim(v.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
);
