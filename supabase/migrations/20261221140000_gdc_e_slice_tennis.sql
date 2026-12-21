-- GDC Tennis Center (Taboão da Serra) e Slice Tennis (Tamboré, Santana de Parnaíba) (21/12/2026, pedido do Breno: "no
-- Taboão tem a GDC, tem a Slice Tennis em Alphaville, procure mais"). Mesmas regras dos SQL de pesquisa: sem foto,
-- publicada sem o selo de confirmada, o insert roda sem usuário e não dispara código nem pedido; não entra nome que já
-- existe (comparação sem acento).
--
-- GDC Tennis Center: Rua Maria Mari, 323-A, Jardim Monte Alegre, Taboão da Serra, CEP 06755-390 (Facebook e Instagram
--   @gdctennis da própria academia e o cadastro da empresa, GDC Tennis Center Gestão de Esportes Ltda): 3 quadras de
--   saibro, 1 coberta e 2 descobertas, aula de tênis e lanchonete. Sem telefone publicado: contato pelo Instagram.
--   Ponto pela rua no mesmo CEP (OpenStreetMap).
-- Slice Tennis: Alameda África, 619, Tamboré, Santana de Parnaíba, CEP 06543-306 (site da academia, Waze, VERO e
--   Telelistas): 7 quadras de saibro, cobertas e descobertas (as fontes divergem em quantas são cobertas: fica sem a
--   contagem), aulas, locação e escolinha; WhatsApp (11) 97144-0538 (site e Waze), fixo (11) 4152-3159; Instagram
--   @slicetennis. Horário de fora (as fontes divergem). Sem ponto: o admin localiza na primeira visita.
-- De fora: Saibro 21 e Academia Santana Tênis (Cotia), cada uma com uma fonte só; Alphaville Tênis Clube (clube).

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, v.cidade, v.endereco, v.lat, v.lng, v.phone, v.telefone, v.instagram,
  v.site, v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, v.quadras::jsonb, v.amenities::jsonb,
  v.catalogo::jsonb, '{}'::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  ('GDC Tennis Center', 'Rua Maria Mari', '323-A', 'Jardim Monte Alegre', 'Taboão da Serra',
   'Rua Maria Mari, 323-A - Jardim Monte Alegre, Taboão da Serra - 06755-390', -23.6049948, -46.7664534,
   '', null, '@gdctennis', '', '["aulas_proprias"]', '["saibro"]', '["coberta", "descoberta"]',
   '{"saibro_coberta": 1, "saibro_descoberta": 2, "rapida_coberta": 0, "rapida_descoberta": 0}', '["lanchonete"]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]'),
  ('Slice Tennis', 'Alameda África', '619', 'Tamboré', 'Santana de Parnaíba',
   'Alameda África, 619 - Tamboré, Santana de Parnaíba - 06543-306', null, null,
   '(11) 97144-0538', '1141523159', '@slicetennis', 'https://slicetennis.com.br', '["aulas_proprias", "locacao"]',
   '["saibro"]', '["coberta", "descoberta"]', '{}', '["lanchonete", "loja"]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}]')
) as v(name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram, site, modalidades, pisos,
  cobertura, quadras, amenities, catalogo)
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
      = translate(lower(btrim(v.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
);
