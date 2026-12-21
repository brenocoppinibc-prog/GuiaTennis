-- MD Tennis (Atibaia) e João Soares Academia de Tênis (Campinas) (21/12/2026, confirmadas pelo Breno com os prints da
-- ficha do Google e do WhatsApp Business). Mesmas regras dos SQL de pesquisa: sem foto, publicada sem o selo de
-- confirmada, o insert roda sem usuário e não dispara código nem pedido; não entra nome que já existe (comparação sem
-- acento). Sem ponto no mapa: o admin localiza.
--
-- MD Tennis: WhatsApp Business (11) 94080-4706 ("Aulas de tênis e Beach Sports em 3 endereços"; quadras de saibro nas
--   fotos das unidades); endereço e horário da ficha: Rua Remo Alfonsi, 101 - Vila Petrópolis, Atibaia - 12946-440; de
--   segunda a sexta, das 7h às 11h e das 14h às 20h30; sábado das 7h às 12h; domingo das 8h às 12h.
-- João Soares Academia de Tênis: ficha do Google (instrutor de tênis, 4,8 com 59 avaliações), Rua Egberto Ferreira de
--   Arruda Camargo, 700 - Parque da Hípica, Campinas - 13092-621; WhatsApp (19) 99198-2152. O horário completo não
--   aparece no print e fica para a academia preencher.

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, v.cidade, v.endereco, null, null, v.phone, null, '', '',
  '["aulas_proprias"]'::jsonb, v.pisos::jsonb, '[]'::jsonb, '{}'::jsonb, '[]'::jsonb, '[]'::jsonb, v.horario::jsonb,
  'custom', 'published', 'basico', false, 'academia'
from (values
  ('MD Tennis', 'Rua Remo Alfonsi', '101', 'Vila Petrópolis', 'Atibaia',
   'Rua Remo Alfonsi, 101 - Vila Petrópolis, Atibaia - 12946-440', '(11) 94080-4706', '["saibro"]',
   '{"modo": "igual", "nota": "De segunda a sexta, fecha das 11h às 14h.", "semana": {"de": "07:00", "ate": "20:30", "fechado": false}, "sabado": {"de": "07:00", "ate": "12:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "12:00", "fechado": false}}'),
  ('João Soares Academia de Tênis', 'Rua Egberto Ferreira de Arruda Camargo', '700', 'Parque da Hípica', 'Campinas',
   'Rua Egberto Ferreira de Arruda Camargo, 700 - Parque da Hípica, Campinas - 13092-621', '(19) 99198-2152', '[]', '{}')
) as v(name, address, numero, bairro, cidade, endereco, phone, pisos, horario)
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
      = translate(lower(btrim(v.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
);
