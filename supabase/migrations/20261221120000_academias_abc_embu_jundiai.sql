-- Academias do ABC, de Embu das Artes e de Jundiaí (21/12/2026, pedido do Breno: "pesquise mais quadras nas cidades
-- que já temos algumas academias como Jundiaí, Atibaia, Bragança, Campinas" e "quero adicionar academias do Taboão,
-- Embu, ABC"). Mesmas regras dos SQL de pesquisa: sem foto, publicada sem o selo de confirmada, o insert roda sem
-- usuário e não dispara código nem pedido; não entra nome que já existe (comparação sem acento).
--
-- Fast Tennis (site da rede, fasttennis.com.br/unidades): Álvaro Guimarães e Centro (São Bernardo do Campo), Campestre e
--   Jardim (Santo André), São Caetano e Anhanguera (Jundiaí), com o piso, as quadras e a cobertura da página de cada
--   uma; WhatsApp central da rede, (41) 9171-5208.
-- Malheiro Tênis São Bernardo: Rua Tietê, 255, Rudge Ramos (Wellhub: aulas de tênis, horário, vestiário; a mesma rua
--   do São Bernardo Tênis Clube no Wellhub).
-- Pro Team Tennis: Estrada dos Alvarenga, 4027, Assunção, São Bernardo do Campo (TotalPass, com o pino, o WhatsApp e o
--   horário que a própria academia preenche).
-- Arena Embu Tennis e Beach Sports: Estrada Kaiko, 3300, Embu das Artes (Wellhub: aulas de tênis e beach tennis,
--   Instagram, telefone e horário).
-- Vtennisteam: Rodovia Vereador Geraldo Dias, s/n, Parque Centenário, Jundiaí (Solutudo e Tribuna de Jundiaí: endereço,
--   telefones e site; quadras de saibro). Horário de fora (as fontes divergem).
-- Ponto no mapa só onde há o número (OpenStreetMap) ou o pino da academia (TotalPass); as outras ficam sem ponto e o
-- admin localiza na primeira visita.
-- De fora: Taboão da Serra (nenhuma academia de tênis com fonte; só beach tennis e professores avulsos); Atibaia,
--   Bragança Paulista e Campinas (nada novo além do que já está no Guia); Academia André Tênis (fica em Limeira).

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, v.cidade, v.endereco, v.lat, v.lng, v.phone, v.telefone, v.instagram,
  v.site, v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, v.quadras::jsonb, v.amenities::jsonb,
  v.catalogo::jsonb, v.horario::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  ('Fast Tennis Álvaro Guimarães', 'Avenida Álvaro Guimarães', '180', 'Planalto', 'São Bernardo do Campo',
   'Avenida Álvaro Guimarães, 180 - Planalto, São Bernardo do Campo', -23.6915003, -46.5676515,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/alvaro-guimaraes', '["aulas_proprias"]', '["rapida"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 1}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Centro São Bernardo', 'Rua João Pessoa', '535', 'Centro', 'São Bernardo do Campo',
   'Rua João Pessoa, 535 - Centro, São Bernardo do Campo', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/centro-sao-bernardo', '["aulas_proprias"]', '["rapida"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 1}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Campestre', 'Rua Comendador Antônio Benvenuto Batáglia', '75', 'Santa Maria', 'Santo André',
   'Rua Comendador Antônio Benvenuto Batáglia, 75 - Santa Maria, Santo André', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/campestre', '["aulas_proprias"]', '["saibro", "rapida"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 1}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Jardim Santo André', 'Avenida Dom Pedro II', '835', 'Jardim', 'Santo André',
   'Avenida Dom Pedro II, 835 - Jardim, Santo André', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/jardim', '["aulas_proprias"]', '["saibro"]', '["coberta"]',
   '{"saibro_coberta": 1, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis São Caetano', 'Avenida Guido Aliberti', '3975', 'Jardim São Caetano', 'São Caetano do Sul',
   'Avenida Guido Aliberti, 3975 - Jardim São Caetano, São Caetano do Sul', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/sao-caetano', '["aulas_proprias"]', '["rapida"]', '["coberta", "descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 0, "rapida_coberta": 1, "rapida_descoberta": 1}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Anhanguera', 'Rua Aurora Germano de Lemos', '228', 'Vila Guarani', 'Jundiaí',
   'Rua Aurora Germano de Lemos, 228 - Vila Guarani, Jundiaí', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/anhanguera', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Malheiro Tênis São Bernardo', 'Rua Tietê', '255', 'Rudge Ramos', 'São Bernardo do Campo',
   'Rua Tietê, 255 - Rudge Ramos, São Bernardo do Campo - 09615-000', null, null,
   '(11) 99526-0887', null, '', '', '["aulas_proprias"]', '[]', '[]', '{}', '["vestiario", "assinatura_fitness"]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "06:00", "ate": "20:00", "fechado": false}, "domingo": {"de": "06:00", "ate": "20:00", "fechado": false}}'),
  ('Pro Team Tennis', 'Estrada dos Alvarenga', '4027', 'Assunção', 'São Bernardo do Campo',
   'Estrada dos Alvarenga, 4027 - Assunção, São Bernardo do Campo - 09850-550', -23.7055076, -46.6420096,
   '(11) 99347-1109', null, '', '', '["aulas_proprias"]', '[]', '[]', '{}', '["vestiario", "assinatura_fitness"]',
   '[]',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "13:00", "fechado": false}, "domingo": {"de": "07:00", "ate": "12:00", "fechado": false}}'),
  ('Arena Embu Tennis e Beach Sports', 'Estrada Kaiko', '3300', 'Chácaras Embu Colonial', 'Embu das Artes',
   'Estrada Kaiko, 3300 - Chácaras Embu Colonial, Embu das Artes - 06844-000', null, null,
   '(11) 93905-6149', null, '@arenaembu', '', '["aulas_proprias"]', '[]', '[]', '{}', '["vestiario", "lanchonete", "wifi", "acessibilidade", "assinatura_fitness"]',
   '[]',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "16:00", "fechado": false}}'),
  ('Vtennisteam', 'Rodovia Vereador Geraldo Dias', '', 'Parque Centenário', 'Jundiaí',
   'Rodovia Vereador Geraldo Dias, s/n - Parque Centenário, Jundiaí - 13214-788', null, null,
   '(11) 94179-5010', '1145821050', '', 'https://vtennisteam.com.br', '["aulas_proprias", "locacao"]', '["saibro"]', '[]', '{}', '[]',
   '[]', '{}')
) as v(name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram, site, modalidades, pisos,
  cobertura, quadras, amenities, catalogo, horario)
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
      = translate(lower(btrim(v.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
);
