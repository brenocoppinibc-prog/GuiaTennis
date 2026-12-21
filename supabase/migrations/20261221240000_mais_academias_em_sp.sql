-- Mais academias de tênis em São Paulo (21/12/2026, pedido do Breno: "procure mais em SP"). Mesmas regras dos SQL de
-- pesquisa: sem foto, publicada sem o selo de confirmada, o insert roda sem usuário e não dispara código nem pedido; não
-- entra nome que já existe (comparação sem acento). Sem ponto no mapa: o admin localiza.
--
-- Ability Tennis (Saúde): TotalPass (tênis e beach tennis, telefone, site, horário, Wi-Fi).
-- Sumaré Esportes (Perdizes): Wellhub (aulas de tênis em grupo e locação de quadras de tênis, telefone, site, horário,
--   aluguel de raquete; 4,94 com 590 avaliações). A página avisa o recesso de 20/12/2026 a 04/01/2027.
-- Kadima Tênis (Santa Cecília): site da academia (aulas e locações, telefone, endereço) e cadastro da empresa (CEP).
-- Limão Tênis (Limão): site da academia (5 quadras de saibro e rápida, cobertas; estacionamento grátis com manobrista);
--   TotalPass (endereço, WhatsApp, Instagram, vestiário, lanchonete, Wi-Fi). O horário diverge entre as fontes e fica
--   para a academia preencher.
-- De fora (enviadas ao Breno para confirmar): Kuadra Tennis (Pinheiros, um diretório só), Gusta Academia de Tênis
--   (Jabaquara, sem telefone), Limão Tênis Marginal (Av. Presidente Castelo Branco, 7377, só no site), Tênis Levi Gomes
--   (sem contato) e Tennis Action (Instagram de outro clube).

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, 'São Paulo', v.endereco, null, null, v.phone, null, v.instagram, v.site,
  v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, '{}'::jsonb, v.amenities::jsonb, '[]'::jsonb,
  v.horario::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  ('Ability Tennis', 'Rua Guapiacu', '363', 'Saúde', 'Rua Guapiacu, 363 - Saúde, São Paulo - 04024-020',
   '(11) 99943-1228', '', 'https://abilitytennis.com.br', '["aulas_proprias"]', '[]', '[]', '["wifi", "assinatura_fitness"]',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "", "ate": "", "fechado": true}}'),
  ('Sumaré Esportes', 'Rua Urbanizadora', '55', 'Perdizes', 'Rua Urbanizadora, 55 - Perdizes, São Paulo - 01252-040',
   '(11) 99234-9977', '', 'https://sumareesportes.com.br', '["aulas_proprias", "locacao"]', '[]', '[]', '["raquete", "assinatura_fitness"]',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "14:00", "fechado": false}, "domingo": {"de": "09:00", "ate": "13:00", "fechado": false}}'),
  ('Kadima Tênis', 'Rua das Palmeiras', '241', 'Santa Cecília', 'Rua das Palmeiras, 241 - Santa Cecília, São Paulo - 01226-010',
   '(11) 96425-2515', '', 'https://kadimatenis.com.br', '["aulas_proprias", "locacao"]', '[]', '[]', '[]', '{}'),
  ('Limão Tênis', 'Rua Madalena Madureira', '9', 'Limão', 'Rua Madalena Madureira, 9 - Limão, São Paulo - 02551-040',
   '(11) 99385-9310', '@limaotenis', 'https://limaotenis.com.br', '["aulas_proprias"]', '["saibro", "rapida"]', '["coberta"]',
   '["estacionamento_gratuito", "vestiario", "lanchonete", "wifi", "agua", "assinatura_fitness"]', '{}')
) as v(name, address, numero, bairro, endereco, phone, instagram, site, modalidades, pisos, cobertura, amenities, horario)
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
      = translate(lower(btrim(v.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
);
