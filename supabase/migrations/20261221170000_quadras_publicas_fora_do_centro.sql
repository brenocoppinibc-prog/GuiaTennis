-- Mais quadras públicas nas cidades do Guia (21/12/2026, pedido do Breno: "procure as quadras públicas em todas as
-- cidades que já temos no site"). Tipo 'publica' (regra 296: sem contato e sem catálogo), sem foto, publicadas sem o selo
-- de confirmada; não entra nome que já existe (comparação sem acento). Sem ponto no mapa: o admin localiza.
--
-- Parque Ibirapuera (São Paulo): 2 quadras de saibro entregues em 2023 pela Urbia (concessionária do parque) com a
--   Renault, abertas aos visitantes (Urbia, Autodata e Prefeitura de São Paulo). As regras de uso não são publicadas:
--   o texto pede para confirmar na administração do parque.
-- Parque Mundo das Crianças (Jundiaí): 4 quadras de tênis; parque gratuito, de terça a domingo, das 7h às 17h (fecha
--   às segundas); de terça a sexta o acesso às quadras é livre e, no fim de semana e nos feriados, com agendamento
--   gratuito no site do parque (Prefeitura de Jundiaí, Gazeta SP e São Paulo para Crianças).
-- De fora (o uso livre e gratuito não é confirmado): Bolão (Jundiaí), Parque Celso Daniel (Santo André), Parque Elis
--   Regina (São Caetano do Sul, com cobrança por hora), Parque Dom José (Barueri) e os Centros Esportivos de São Paulo.
--   Nas outras cidades do Guia, nenhuma quadra pública de tênis com fonte.

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, como_usar, source, status, plano,
  confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, v.cidade, v.endereco, null, null, '', null, '', v.site, '[]'::jsonb,
  v.pisos::jsonb, '[]'::jsonb, v.quadras::jsonb, '[]'::jsonb, '[]'::jsonb, v.horario::jsonb, v.como_usar, 'custom',
  'published', 'basico', false, 'publica'
from (values
  ('Parque Ibirapuera', 'Avenida Pedro Álvares Cabral', '', 'Vila Mariana', 'São Paulo',
   'Avenida Pedro Álvares Cabral, s/n - Vila Mariana, São Paulo', '', '["saibro"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 2, "rapida_coberta": 0, "rapida_descoberta": 0}', '{}',
   'São 2 quadras de saibro dentro do parque, abertas aos visitantes. Confirme as regras de uso com a administração do parque.'),
  ('Parque Mundo das Crianças', 'Rodovia João Cereser, Pista Sul', 'km 64,4', 'Jardim Ermida', 'Jundiaí',
   'Rodovia João Cereser, Pista Sul, km 64,4, Jundiaí', 'https://www.mundodascriancasjundiai.com.br/agendamento/', '[]', '{}',
   '{"modo": "dia", "nota": "", "seg": {"de": "", "ate": "", "fechado": true}, "ter": {"de": "07:00", "ate": "17:00", "fechado": false}, "qua": {"de": "07:00", "ate": "17:00", "fechado": false}, "qui": {"de": "07:00", "ate": "17:00", "fechado": false}, "sex": {"de": "07:00", "ate": "17:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "17:00", "fechado": false}, "domingo": {"de": "07:00", "ate": "17:00", "fechado": false}}',
   'São 4 quadras de tênis no parque, de uso gratuito. De terça a sexta, o acesso é livre; no fim de semana e nos feriados, é preciso agendar pelo site do parque, também de graça.')
) as v(name, address, numero, bairro, cidade, endereco, site, pisos, quadras, horario, como_usar)
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
      = translate(lower(btrim(v.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
);
