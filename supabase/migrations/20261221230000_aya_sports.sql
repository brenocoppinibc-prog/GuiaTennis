-- AYA Sports (Vila Vermelha, São Paulo) (21/12/2026, pedido do Breno: "adicione a aya sports no site"). Mesmas regras
-- dos SQL de pesquisa: sem foto, publicada sem o selo de confirmada, o insert roda sem usuário e não dispara código nem
-- pedido; não entra nome que já existe (comparação sem acento). Sem ponto no mapa: o admin localiza.
--
-- Site da academia (ayasports.com.br, pela busca): 3 quadras de tênis de saibro cobertas (além de pickleball e beach
--   tennis), aulas avulsas ou em pacote, locação de quadra e day use; Instagram @aya.sportss; (11) 91913-7000.
-- TotalPass: Rua Bogaert, 148 - Vila Vermelha, São Paulo - 04298-020; WhatsApp (11) 91913-7000; de segunda a sexta,
--   das 6h às 22h; sábado das 8h às 18h; domingo das 8h às 16h; vestiário, estacionamento pago (com manobrista),
--   lanchonete, loja, Wi-Fi, bebedouro e banheiro acessível. O site cita o número 152; fica o 148, que o TotalPass, o
--   Minha Quadra e os outros guias trazem.

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select 'AYA Sports', 'Rua Bogaert', '148', 'Vila Vermelha', 'São Paulo',
  'Rua Bogaert, 148 - Vila Vermelha, São Paulo - 04298-020', null, null, '(11) 91913-7000', null, '@aya.sportss',
  'https://ayasports.com.br', '["aulas_proprias", "locacao"]'::jsonb, '["saibro"]'::jsonb, '["coberta"]'::jsonb,
  '{"saibro_coberta": 3, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 0}'::jsonb,
  '["vestiario", "estacionamento_pago", "lanchonete", "loja", "wifi", "agua", "acessibilidade", "assinatura_fitness"]'::jsonb,
  '[]'::jsonb,
  '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "16:00", "fechado": false}}'::jsonb,
  'custom', 'published', 'basico', false, 'academia'
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc') = 'aya sports'
);
