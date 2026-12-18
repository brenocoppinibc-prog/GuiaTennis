-- Três academias de SP que só a TotalPass confirma (17/12/2026; o Breno, perguntado se entravam mesmo com uma fonte
-- só: "sim"). Os dados são os que a própria academia preenche na página dela na TotalPass (endereço, pino no mapa,
-- WhatsApp, Instagram e horário). Mesmas regras do 20261217120000: sem foto, sem o selo de confirmada, o insert roda
-- sem usuário e não dispara código nem pedido. "Bebedouro" vira "Água grátis".

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, 'São Paulo', v.endereco, v.lat, v.lng, v.phone, null, v.instagram, '',
  '[]'::jsonb, '[]'::jsonb, '[]'::jsonb, '{}'::jsonb, '["agua", "assinatura_fitness"]'::jsonb, '[]'::jsonb,
  v.horario::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  ('HMG Academia de Tênis', 'Rua Claudia', '507', 'Vila Marieta', 'Rua Claudia, 507 - Vila Marieta, São Paulo - 03617-000',
   -23.5175412, -46.5263822, '(11) 99666-8545', '@hmgtenis',
   '{"modo": "igual", "nota": "", "semana": {"de": "08:00", "ate": "18:00", "fechado": false}, "sabado": {"de": "", "ate": "", "fechado": true}, "domingo": {"de": "", "ate": "", "fechado": true}}'),
  ('Alver Tênnis', 'Rua João Batista Mendo', '150', 'Jardim Avelino',
   'Rua João Batista Mendo, 150 - Jardim Avelino, São Paulo - 03227-040', -23.5872674, -46.5703881, '(11) 96432-7133',
   '@alver_tennis_007',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "06:00", "ate": "12:00", "fechado": false}, "domingo": {"de": "", "ate": "", "fechado": true}}'),
  ('Split Tennis SP', 'Avenida Nova Cantareira', '4120', 'Tremembé',
   'Avenida Nova Cantareira, 4120 - Tremembé, São Paulo - 02341-001', -23.4645119, -46.6164639, '(11) 94310-0020',
   '@split_tenis_',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "10:00", "ate": "17:00", "fechado": false}, "domingo": {"de": "", "ate": "", "fechado": true}}')
) as v(name, address, numero, bairro, endereco, lat, lng, phone, instagram, horario)
where not exists (
  select 1 from public.academias a where lower(btrim(a.name)) = lower(btrim(v.name))
);
