-- Mais academias de tênis nas cidades que já estão no Guia (21/12/2026, pedido do Breno: "quero mais quadras de tênis no
-- site nas cidades que já temos"). Mesmas regras dos SQL de pesquisa: sem foto, publicada sem o selo de confirmada, o
-- insert roda sem usuário e não dispara código nem pedido; não entra nome que já existe (comparação sem acento). Sem
-- ponto no mapa: o admin localiza.
--
-- Pavão Tennis (Vila Gilda, Santo André): TotalPass (tênis e beach tennis, telefone, Instagram, horário, comodidades);
--   sede do projeto A Bola da Vez (ABC da Comunicação).
-- WBT Team Competition (Parque Continental, São Paulo): Wellhub (arena com tênis adulto e infantil, telefone, Instagram,
--   horário, vestiário).
-- Grand Slam SPAC (Socorro, São Paulo): TotalPass (tênis, telefone, horário, vestiário). O estacionamento aparece como
--   grátis, pago e conveniado e fica de fora.
-- Tennis Lab (Butantã, São Paulo): TotalPass (tênis, site, horário, estacionamento grátis, vestiário); sem telefone na
--   fonte, contato pelo site.
-- De fora (enviadas ao Breno para confirmar): Tênis Levi Gomes, Tennis Action, Tietê Tênis (mesmo endereço da Malheiro
--   Tênis São Bernardo), Next Champions (mesmo endereço da Advantage Tennis), Ponto Alto (mesmo endereço do CT Bruno
--   Figlia), MD Tennis Unidade 2, OnShape, Toqplay, Academia de Tênis João Soares, São Caetano Esporte Clube e SESI
--   Jundiaí.

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, v.cidade, v.endereco, null, null, v.phone, null, v.instagram,
  v.site, v.modalidades::jsonb, '[]'::jsonb, '[]'::jsonb, '{}'::jsonb, v.amenities::jsonb,
  '[]'::jsonb, v.horario::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  ('Pavão Tennis', 'Rua Ouro Preto', '50', 'Vila Gilda', 'Santo André',
   'Rua Ouro Preto, 50 - Vila Gilda, Santo André - 09190-450',
   '(11) 93082-5222', '@pavao.tennis', '', '["aulas_proprias"]',
   '["vestiario", "estacionamento_pago", "lanchonete", "loja", "wifi", "agua", "acessibilidade", "assinatura_fitness"]',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "17:00", "fechado": false}, "domingo": {"de": "07:00", "ate": "17:00", "fechado": false}}'),
  ('WBT Team Competition', 'Rua Doutor Augusto Meirelles Reis Neto', '18', 'Parque Continental', 'São Paulo',
   'Rua Doutor Augusto Meirelles Reis Neto, 18 - Parque Continental, São Paulo - 05325-090',
   '(11) 3763-0066', '@wbt_tennis', '', '["aulas_proprias"]', '["vestiario", "assinatura_fitness"]',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "23:00", "fechado": false}, "domingo": {"de": "07:00", "ate": "22:00", "fechado": false}}'),
  ('Grand Slam SPAC', 'Avenida Atlântica', '1448', 'Socorro', 'São Paulo',
   'Avenida Atlântica, 1448 - Socorro, São Paulo - 04768-100',
   '(11) 93202-5844', '', '', '["aulas_proprias"]', '["vestiario", "assinatura_fitness"]',
   '{"modo": "dia", "nota": "", "seg": {"de": "06:00", "ate": "23:30", "fechado": false}, "ter": {"de": "06:00", "ate": "23:30", "fechado": false}, "qua": {"de": "06:00", "ate": "23:30", "fechado": false}, "qui": {"de": "06:00", "ate": "23:30", "fechado": false}, "sex": {"de": "06:00", "ate": "18:30", "fechado": false}, "sabado": {"de": "", "ate": "", "fechado": true}, "domingo": {"de": "06:00", "ate": "18:30", "fechado": false}}'),
  ('Tennis Lab', 'Rua Alvarenga', '2400', 'Butantã', 'São Paulo',
   'Rua Alvarenga, 2400 - Butantã, São Paulo - 05509-006',
   '', '', 'https://tennislabsp.com.br', '["aulas_proprias"]',
   '["vestiario", "estacionamento_gratuito", "wifi", "agua", "assinatura_fitness"]',
   '{"modo": "dia", "nota": "", "seg": {"de": "06:00", "ate": "22:00", "fechado": false}, "ter": {"de": "06:00", "ate": "22:00", "fechado": false}, "qua": {"de": "06:00", "ate": "22:00", "fechado": false}, "qui": {"de": "06:00", "ate": "22:00", "fechado": false}, "sex": {"de": "06:00", "ate": "21:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "16:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "12:00", "fechado": false}}')
) as v(name, address, numero, bairro, cidade, endereco, phone, instagram, site, modalidades, amenities, horario)
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
      = translate(lower(btrim(v.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
);
