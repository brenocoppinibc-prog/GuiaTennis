-- Academias de tênis perto dos bairros buscados no painel (28/12/2026, pedido do Breno: "intensifique as academias no
-- site desses bairros": Tamboré, Bairro da Coroa e Vila Isolina Mazzei em São Paulo, Vila Tibério em Ribeirão Preto e
-- Cotia). Mesmas regras dos SQL de pesquisa: sem foto, publicada sem o selo de confirmada, o insert roda sem usuário e
-- não dispara código nem pedido; não entra nome que já existe (comparação sem acento). Sem ponto no mapa: o admin
-- localiza.
--
-- Ribeirão Preto (cidade nova no Guia):
--   Strang Tennis Camp: site da academia (6 quadras de saibro, 2 cobertas, e 2 de piso rápido; aulas; WhatsApp).
--   AF Sports (Adriano Ferreira Tennis Team): site da academia (turmas por nível no saibro; telefone).
--   Naufel Tennis (Bonfim Paulista): site da academia (3 quadras; aulas em grupo ou individuais e locação).
--   Fast Tennis Nova Aliança Sul: site da rede (2 quadras de saibro descobertas, uma infantil; aulas em turma a partir de
--     R$ 419 por mês; primeira aula grátis; estacionamento; WhatsApp central da rede).
-- Cotia (Granja Viana):
--   Top Tênis Granja Viana: site da academia (3 quadras cobertas; aulas e locação; vestiário e estacionamento).
--   Escola Dinho Tennis: site da escola (aulas de segunda a sexta, das 7h às 9h e das 17h às 22h, e aos sábados).
-- De fora (só diretórios, sem conferir): Nortennis (Mandaqui), Zuquim Tênis (Santana), Tennis Hill, Polisport e Tennis
--   Ranch (Granja Viana), Quadra de Tênis ETEC e Jacaré Tennis (Ribeirão Preto) e o Tennis Coach Alphaville (professor
--   sem endereço).

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, v.cidade, v.endereco, null, null, v.phone, null, v.instagram, v.site,
  v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, v.quadras::jsonb, v.amenities::jsonb, '[]'::jsonb,
  v.horario::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  ('Strang Tennis Camp', 'Rodovia Anel Viário', 'km 318', 'Quinta da Boa Vista', 'Ribeirão Preto',
   'Rodovia Anel Viário, km 318 - Condomínio Quinta da Boa Vista, Bloco A, Ribeirão Preto', '(16) 99797-9715', '',
   'https://www.strangtenniscamp.com.br', '["aulas_proprias"]', '["saibro", "rapida"]', '["coberta", "descoberta"]', '{}', '[]', '{}'),
  ('AF Sports', 'Avenida Luiz Eduardo Toledo Prado', '1354', 'Vila do Golf', 'Ribeirão Preto',
   'Avenida Luiz Eduardo Toledo Prado, 1354 - Vila do Golf, Ribeirão Preto', '(16) 99336-6650', '',
   'https://www.afsports.com.br', '["aulas_proprias"]', '["saibro"]', '[]', '{}', '[]', '{}'),
  ('Naufel Tennis', 'Rua José Fregonezi', '2995', 'Bonfim Paulista', 'Ribeirão Preto',
   'Rua José Fregonezi, 2995 - Bonfim Paulista, Ribeirão Preto', '', '',
   'https://www.naufeltennis.com', '["aulas_proprias", "locacao"]', '[]', '[]', '{}', '[]', '{}'),
  ('Fast Tennis Nova Aliança Sul', 'Rua Uberaba', '165', 'Nova Aliança', 'Ribeirão Preto',
   'Rua Uberaba, 165 - Nova Aliança, Ribeirão Preto', '(41) 9171-5208', '@fasttennisbrasil',
   'https://fasttennis.com.br/fast-tennis-nova-alianca-sul/', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 2, "rapida_coberta": 0, "rapida_descoberta": 0}', '["estacionamento_gratuito"]', '{}'),
  ('Top Tênis Granja Viana', 'Estrada Leme', '05', 'Granja Viana', 'Cotia',
   'Estrada Leme, 05 - Granja Viana, Cotia', '(11) 98323-7226', '', 'https://toptenisquadracoberta.com.br',
   '["aulas_proprias", "locacao"]', '[]', '["coberta"]', '{}', '["vestiario", "estacionamento_gratuito"]', '{}'),
  ('Escola Dinho Tennis', 'Avenida São Camilo', '929', 'Granja Viana', 'Cotia',
   'Avenida São Camilo, 929 - Granja Viana, Cotia', '(11) 4554-6352', '', 'https://dinhotennis.com.br',
   '["aulas_proprias"]', '[]', '[]', '{}', '[]',
   '{"modo": "igual", "nota": "De segunda a sexta, das 7h às 9h e das 17h às 22h; também há aulas aos sábados.", "semana": {"de": "07:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "", "ate": "", "fechado": false}, "domingo": {"de": "", "ate": "", "fechado": false}}')
) as v(name, address, numero, bairro, cidade, endereco, phone, instagram, site, modalidades, pisos, cobertura, quadras, amenities, horario)
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
      = translate(lower(btrim(v.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
);
