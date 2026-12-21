-- Kuadra Tennis e Gusta Academia de Tênis; tira a Limão Tênis repetida (21/12/2026, Breno: "as duas Limão estão no site,
-- confira; coloque a Kuadra e a Gusta"). Mesmas regras dos SQL de pesquisa: sem foto, publicada sem o selo de
-- confirmada, o insert roda sem usuário e não dispara código nem pedido; não entra nome que já existe (comparação sem
-- acento). Sem ponto no mapa: o admin localiza.
--
-- 1. O banco de verdade já tem a "Limão Tennis Club" (Rua Madalena Madureira, 9) e a "Limão Tênis Marginal". A "Limão
--    Tênis" do SQL 20261221240000 repete a primeira com outro nome e sai (só enquanto é a ficha da pesquisa).
-- 2. Kuadra Tennis (Pinheiros): Central da Raquete (endereço, telefone), confirmada pelo Breno.
-- 3. Gusta Academia de Tênis (Vila do Encontro): ficha do Google no print do Breno (endereço, WhatsApp, "tem quadra de
--    tênis", banheiro, fecha às 23h) e o resumo da busca: desde 2012, 2 quadras (1 de saibro descoberta e 1 rápida),
--    aulas mensais ou avulsas, escolinha de 5 a 12 anos, locação avulsa ou mensal, ranking e torneios; Instagram
--    @gustatenis. O horário completo não aparece e fica para a academia preencher.
-- De fora, a pedido do Breno: Tênis Levi Gomes e Tennis Action.

delete from public.academias a
where a.name = 'Limão Tênis' and a.endereco like 'Rua Madalena Madureira, 9%' and a.source = 'custom'
  and a.confirmada = false
  and not exists (select 1 from public.academia_vinculos v where v.academia_id = a.id);

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, 'São Paulo', v.endereco, null, null, v.phone, null, v.instagram, '',
  v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, v.quadras::jsonb, '[]'::jsonb, '[]'::jsonb, '{}'::jsonb,
  'custom', 'published', 'basico', false, 'academia'
from (values
  ('Kuadra Tennis', 'Rua Cardeal Arcoverde', '821', 'Pinheiros', 'Rua Cardeal Arcoverde, 821 - Pinheiros, São Paulo - 05407-001',
   '(11) 92500-0821', '', '["aulas_proprias"]', '[]', '[]', '{}'),
  ('Gusta Academia de Tênis', 'Avenida Barro Branco', '48', 'Vila do Encontro',
   'Avenida Barro Branco, 48 - Vila do Encontro, São Paulo - 04324-090',
   '(11) 98686-8927', '@gustatenis', '["aulas_proprias", "locacao"]', '["saibro", "rapida"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 1}')
) as v(name, address, numero, bairro, endereco, phone, instagram, modalidades, pisos, cobertura, quadras)
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
      = translate(lower(btrim(v.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
);
