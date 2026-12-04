-- Academias de São Paulo pesquisadas pelo GuiaTennis (04/12/2026, pedido do Breno: "busque as informações
-- públicas das academias aqui de São Paulo, preenchendo elas no site com informações atraídas pelo Google e
-- certificadas, sem repetir as 41 academias que estão no site").
--
-- Só entra o que bate em mais de uma fonte pública (o site ou a rede social da própria academia, o Wellhub, a
-- TotalPass e os guias de bairro): nome, endereço e contato. O que as fontes contradizem ficou de fora (as
-- unidades da PlayTennis em Campo Belo, Anália Franco e Ibirapuera, com endereços diferentes no site da rede e no
-- Wellhub; o WhatsApp da unidade Santana). Sem foto: as fotos do Google e das redes são das academias.
-- Sem coordenada: o site do admin localiza o endereço sozinho na primeira visita (completarCoordenadas).
-- No ar como as fichas cadastradas pelo admin: publicada, sem o selo de confirmada pela academia. O insert roda
-- sem usuário (auth.uid() nulo): os gatilhos não mandam código de WhatsApp nem pedido de acesso.
-- Não repete: academia com o mesmo nome (sem diferença de maiúsculas) já no banco não entra de novo.

insert into public.academias (name, address, numero, bairro, cidade, endereco, phone, telefone, instagram, site,
  modalidades, pisos, cobertura, quadras, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, 'São Paulo', v.endereco, v.phone, v.telefone, v.instagram, v.site,
  v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, v.quadras::jsonb, v.horario::jsonb,
  'custom', 'published', 'basico', false, 'academia'
from (values
  -- Wellhub, Gympass e guia de beach tennis: Rua São Benedito, 1813, e o WhatsApp (11) 93202-5844; Instagram no Wellhub.
  ('Grand Slam Tennis Academy', 'Rua São Benedito', '1813', 'Santo Amaro',
   'Rua São Benedito, 1813 - Santo Amaro, São Paulo - 04735-004', '(11) 93202-5844', null, '@grandslamta', '',
   '["aulas_proprias"]', '[]', '[]', '{}', '{}'),
  -- Wellhub, TotalPass e Letzplay: Av. Francisco Leme, 100; Instagram oficial @eztenis; 1 quadra de saibro e 3 rápidas;
  -- aulas e locação (Facebook da academia).
  ('EZ Tennis', 'Avenida Francisco Leme', '100', 'Parque Fongaro',
   'Avenida Francisco Leme, 100 - Parque Fongaro, São Paulo - 04257-000', '', null, '@eztenis', '',
   '["aulas_proprias", "locacao"]', '["saibro", "rapida"]', '[]', '{}', '{}'),
  -- Site da PlayTennis, Facebook da rede, Wellhub e TotalPass: Rua Bento de Alvarenga, 15; 2 quadras de saibro
  -- cobertas (e 1 de piso sintético descoberta, que o site não tem como mostrar). Telefone: a central da rede em SP.
  ('PlayTennis Santana', 'Rua Bento de Alvarenga', '15', 'Santana',
   'Rua Bento de Alvarenga, 15 - Santana, São Paulo - 02022-090', '', '1128530688', '',
   'https://www.playtennis.com.br/academias/santana',
   '["aulas_proprias"]', '["saibro"]', '["coberta"]',
   '{"saibro_coberta": 2, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 0}', '{}'),
  -- Site da PlayTennis e guia de empresas: Rua Dom Mateus, 45. Telefone: a central da rede em SP.
  ('PlayTennis Ipiranga', 'Rua Dom Mateus', '45', 'Ipiranga',
   'Rua Dom Mateus, 45 - Ipiranga, São Paulo - 01548-030', '', '1128530688', '',
   'https://www.playtennis.com.br/academias',
   '["aulas_proprias"]', '[]', '[]', '{}', '{}'),
  -- Site da Fast Tennis (página da unidade): Avenida Atlântica, 4987, saibro, e o WhatsApp (11) 95310-4796.
  ('Fast Tennis Interlagos', 'Avenida Atlântica', '4987', 'Interlagos',
   'Avenida Atlântica, 4987 - Interlagos, São Paulo', '(11) 95310-4796', null, '',
   'https://fasttennis.com.br/fast-interlagos/',
   '["aulas_proprias"]', '["saibro"]', '[]', '{}', '{}'),
  -- Site da Fast Tennis (página da unidade e lista de unidades): Avenida São Gualter, 1023, saibro.
  ('Fast Tennis Alto de Pinheiros', 'Avenida São Gualter', '1023', 'Alto de Pinheiros',
   'Avenida São Gualter, 1023 - Alto de Pinheiros, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-alto-de-pinheiros/',
   '["aulas_proprias"]', '["saibro"]', '[]', '{}', '{}'),
  -- Site da Fast Tennis e site da unidade: Rua Pedro Bellegarde, 127; 1 quadra de saibro; aulas e reserva avulsa.
  ('Fast Tennis Radial Leste', 'Rua Pedro Bellegarde', '127', 'Tatuapé',
   'Rua Pedro Bellegarde, 127 - Tatuapé, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-radial-leste/',
   '["aulas_proprias", "locacao"]', '["saibro"]', '[]', '{}', '{}'),
  -- Site da academia (apaulistana.com.br): Rua Major Paladino, 611, WhatsApp (11) 98545-0076 e fixo (11) 3021-1355;
  -- quadras de saibro cobertas, aulas e locação (Viva a Cidade); Instagram @paulistanatenis em dois guias.
  ('A Paulistana Academia de Tênis', 'Rua Major Paladino', '611', 'Vila Ribeiro de Barros',
   'Rua Major Paladino, 611 - Vila Ribeiro de Barros, São Paulo', '(11) 98545-0076', '1130211355', '@paulistanatenis',
   'https://www.apaulistana.com.br/',
   '["aulas_proprias", "locacao"]', '["saibro"]', '["coberta"]', '{}', '{}'),
  -- Site da academia (vtacademy.com.br) e guia de empresas: Rua João Álvares Soares, 609, WhatsApp (11) 98711-4281,
  -- saibro, aulas de segunda a sexta das 6h às 22h e fim de semana e feriados das 6h às 18h.
  ('VTA Villegas Tennis Academy', 'Rua João Álvares Soares', '609', 'Campo Belo',
   'Rua João Álvares Soares, 609 - Campo Belo, São Paulo - 04609-003', '(11) 98711-4281', null, '',
   'https://www.vtacademy.com.br/',
   '["aulas_proprias"]', '["saibro"]', '[]', '{}',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "06:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "06:00", "ate": "18:00", "fechado": false}}'),
  -- Foursquare, AcademiasBR e guia de 2026: Rua Baumann, 191, telefone (11) 91095-8887, 4 quadras de tênis cobertas.
  ('Arena Ace', 'Rua Baumann', '191', 'Vila Leopoldina',
   'Rua Baumann, 191 - Vila Leopoldina, São Paulo - 05318-000', '', '11910958887', '', '',
   '[]', '[]', '["coberta"]', '{}', '{}')
) as v(name, address, numero, bairro, endereco, phone, telefone, instagram, site,
       modalidades, pisos, cobertura, quadras, horario)
where not exists (
  select 1 from public.academias a where lower(btrim(a.name)) = lower(btrim(v.name))
);
