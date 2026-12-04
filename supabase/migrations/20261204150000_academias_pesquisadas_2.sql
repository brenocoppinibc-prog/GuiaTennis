-- Academias de São Paulo pesquisadas pelo GuiaTennis, segunda rodada (04/12/2026, pedido do Breno: "vá atrás de
-- mais"). Mesmas regras da primeira rodada (20261204120000_academias_pesquisadas): só o que a própria academia
-- publica ou o que bate em mais de uma fonte; sem foto; sem coordenada (o site do admin localiza o endereço na
-- primeira visita); publicada sem o selo de confirmada; o insert roda sem usuário e não dispara código nem pedido.
--
-- Fast Tennis: endereço e quadras da página de cada unidade e da lista de unidades do site da rede
-- (fasttennis.com.br/unidades). Ficaram de fora: "Fast Planalto" e "Fast General Lecor" (aparecem numa busca e não
-- na outra) e a Fast Jardim (fica em Santo André). A Fast Santana entra sem piso: as páginas dizem saibro numa e
-- quadras rápidas na outra.
-- Ficaram de fora de novo, por endereços diferentes em cada fonte: PlayTennis Campo Belo (Rua Demóstenes, 129 no
-- site; Rua Constantino de Souza, 539 no Wellhub; Rua Comendador Eduardo Saccab, 172 na TotalPass), Anália Franco
-- e Ibirapuera. Com uma fonte só: Tênis Mooca, Match Point (Verbo Divino), Abilitytenis e Kuadra (Pinheiros).
-- Não repete: academia com o mesmo nome (sem diferença de maiúsculas) já no banco não entra de novo.

insert into public.academias (name, address, numero, bairro, cidade, endereco, phone, telefone, instagram, site,
  modalidades, pisos, cobertura, quadras, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, 'São Paulo', v.endereco, v.phone, v.telefone, v.instagram, v.site,
  v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, v.quadras::jsonb, '{}'::jsonb,
  'custom', 'published', 'basico', false, 'academia'
from (values
  -- Zona norte. Cantareira: 4 quadras, 2 rápidas e 2 de saibro.
  ('Fast Tennis Cantareira', 'Avenida Nova Cantareira', '4687', 'Tucuruvi',
   'Avenida Nova Cantareira, 4687 - Tucuruvi, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-cantareira/', '["aulas_proprias"]', '["saibro", "rapida"]', '[]', '{}'),
  ('Fast Tennis Santana', 'Rua Doutor José Augusto César', '35', 'Santana',
   'Rua Doutor José Augusto César, 35 - Santana, São Paulo', '', null, '',
   'https://fasttennis.com.br/unidades/', '["aulas_proprias"]', '[]', '[]', '{}'),
  -- Zona leste.
  ('Fast Tennis Anália Franco', 'Avenida Álvaro Ramos', '2459', 'Quarta Parada',
   'Avenida Álvaro Ramos, 2459 - Quarta Parada, São Paulo - 03331-001', '', null, '',
   'https://fasttennis.com.br/fast-tennis-analia-franco/', '["aulas_proprias"]', '[]', '[]', '{}'),
  ('Fast Tennis Mooca', 'Rua Siqueira Bueno', '1000', 'Belenzinho',
   'Rua Siqueira Bueno, 1000 - Belenzinho, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-mooca/', '["aulas_proprias"]', '[]', '[]', '{}'),
  -- Zona oeste.
  ('Fast Tennis Monte Pascal', 'Rua Monte Pascal', '32', 'City Lapa',
   'Rua Monte Pascal, 32 - City Lapa, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-monte-pascal/', '["aulas_proprias"]', '[]', '[]', '{}'),
  ('Fast Tennis Lapa', 'Avenida José Maria de Faria', '324', 'Lapa de Baixo',
   'Avenida José Maria de Faria, 324 - Lapa de Baixo, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-lapa/', '["aulas_proprias"]', '[]', '[]', '{}'),
  ('Fast Tennis Sumaré', 'Rua Capital Federal', '260', 'Sumaré',
   'Rua Capital Federal, 260 - Sumaré, São Paulo - 01259-010', '', null, '',
   'https://fasttennis.com.br/fast-tennis-sumare/', '["aulas_proprias"]', '[]', '[]', '{}'),
  ('Fast Tennis Morumbi', 'Avenida Giovanni Gronchi', '2735', 'Morumbi',
   'Avenida Giovanni Gronchi, 2735 - Morumbi, São Paulo', '', null, '',
   'https://fasttennis.com.br/unidades/', '["aulas_proprias"]', '["saibro"]', '[]', '{}'),
  ('Fast Tennis Cidade Jardim', 'Rua Ampélio Dionísio Zocchi', '184', 'Morumbi',
   'Rua Ampélio Dionísio Zocchi, 184 - Morumbi, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-cidade-jardim/', '["aulas_proprias"]', '[]', '[]', '{}'),
  -- Zona sul. Vila Olímpia: saibro e uma quadra rápida coberta para as crianças; WhatsApp no site.
  ('Fast Tennis Vila Olímpia', 'Avenida Santo Amaro', '1860', 'Vila Olímpia',
   'Avenida Santo Amaro, 1860 - Vila Olímpia, São Paulo', '(11) 92566-5109', null, '',
   'https://fasttennis.com.br/fast-vila-olimpia/', '["aulas_proprias"]', '["saibro", "rapida"]', '[]', '{}'),
  ('Fast Tennis Brooklin', 'Rua Califórnia', '470', 'Brooklin',
   'Rua Califórnia, 470 - Brooklin, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-brooklin/', '["aulas_proprias"]', '[]', '[]', '{}'),
  ('Fast Tennis Campo Belo', 'Avenida Jornalista Roberto Marinho', '2971', 'Campo Belo',
   'Avenida Jornalista Roberto Marinho, 2971 - Campo Belo, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-campo-belo/', '["aulas_proprias"]', '[]', '[]', '{}'),
  ('Fast Tennis Santo Amaro', 'Rua João Alfredo', '320', 'Santo Amaro',
   'Rua João Alfredo, 320 - Santo Amaro, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-santo-amaro/', '["aulas_proprias"]', '[]', '[]', '{}'),
  ('Fast Tennis Alto da Boa Vista', 'Avenida Adolfo Pinheiro', '810', 'Santo Amaro',
   'Avenida Adolfo Pinheiro, 810 - Santo Amaro, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-alto-da-boa-vista/', '["aulas_proprias"]', '["rapida"]', '[]', '{}'),
  ('Fast Tennis Moema', 'Alameda dos Guaramomis', '1251', 'Planalto Paulista',
   'Alameda dos Guaramomis, 1251 - Planalto Paulista, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-moema/', '["aulas_proprias"]', '["rapida"]', '[]', '{}'),
  ('Fast Tennis Saúde', 'Avenida Miguel Estéfano', '731', 'Vila da Saúde',
   'Avenida Miguel Estéfano, 731 - Vila da Saúde, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-saude/', '["aulas_proprias"]', '["rapida"]', '[]', '{}'),
  ('Fast Tennis Ypiranga', 'Rua Azira Assad Jafet', '22', 'Ipiranga',
   'Rua Azira Assad Jafet, 22 - Ipiranga, São Paulo', '', null, '',
   'https://fasttennis.com.br/unidades/', '["aulas_proprias"]', '["saibro"]', '[]', '{}'),
  -- Alto do Ipiranga: 2 quadras de saibro cobertas, uma para adultos e outra para crianças.
  ('Fast Tennis Alto do Ipiranga', 'Rua Engenheiro Américo de Carvalho Ramos', '97', 'Vila Gumercindo',
   'Rua Engenheiro Américo de Carvalho Ramos, 97 - Vila Gumercindo, São Paulo', '', null, '',
   'https://fasttennis.com.br/fast-tennis-alto-do-ipiranga/', '["aulas_proprias"]', '["saibro"]', '["coberta"]',
   '{"saibro_coberta": 2, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 0}'),
  -- Centro. TotalPass (Rua Dona Ana Néri, 697, Cambuci, e o telefone) e Wellhub (Open Quadra de Tênis, Cambuci).
  ('Open Quadra de Tênis', 'Rua Dona Ana Néri', '697', 'Cambuci',
   'Rua Dona Ana Néri, 697 - Cambuci, São Paulo - 01522-000', '', '11997200697', '', '',
   '[]', '[]', '[]', '{}')
) as v(name, address, numero, bairro, endereco, phone, telefone, instagram, site,
       modalidades, pisos, cobertura, quadras)
where not exists (
  select 1 from public.academias a where lower(btrim(a.name)) = lower(btrim(v.name))
);
