-- Academias com site próprio (07/12/2026, pedido do Breno: "muitas academias tem o site próprio tbm, procure melhor
-- isso"). Mesmas regras de 04/12: o que o site da própria academia publica (e o Wellhub, a TotalPass e o Minha Quadra
-- para conferir); sem foto; sem coordenada (o site do admin localiza na primeira visita); publicada sem o selo de
-- confirmada; o insert roda sem usuário e não dispara código nem pedido. Telefone em "telefone" (o fixo, ou o celular
-- que a página não diz ser WhatsApp); catálogo "Sob consulta" (as páginas não dão preço).
--
-- A Arena Ace volta: o Minha Quadra (7 quadras de saibro, com área coberta), o Foursquare e os guias de 2026 dão
-- quadras de tênis; o Wellhub só vende as aulas de areia de lá (por isso tinha saído em 20261207120000).
-- Ficaram de fora: Kuadra (o site ainda tem texto de modelo, "[PREENCHER…]", e nenhuma outra fonte), Davis Tennis
-- Morumbi (endereço no Wellhub e no Minha Quadra, mas nenhum contato), Tennis Square (as plataformas listam
-- pickleball e musculação) e Advantage Tennis, Next Champions, Grand Slam e EZ Tennis (sem site próprio achado).

insert into public.academias (name, address, numero, bairro, cidade, endereco, phone, telefone, instagram, site,
  modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, 'São Paulo', v.endereco, '', v.telefone, '', v.site,
  v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, v.quadras::jsonb, v.amenities::jsonb, v.catalogo::jsonb,
  v.horario::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  -- winnertennis.com.br (e a TotalPass, no mesmo endereço): 4 quadras de saibro cobertas (e 2 de beach tennis),
  -- lanchonete e vestiário; estacionamento coberto, sem dizer se é grátis.
  ('Winner Tennis Saúde', 'Rua Caramuru', '1606', 'Saúde', 'Rua Caramuru, 1606 - Saúde, São Paulo - 04138-002',
   '1155849077', 'https://winnertennis.com.br/', '["aulas_proprias"]', '["saibro"]', '["coberta"]',
   '{"saibro_coberta": 4, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 0}',
   '["vestiario", "lanchonete", "assinatura_fitness"]', '[]', '{}'),
  -- winnertennis.com.br: 2 quadras de saibro cobertas, lanchonete e vestiário.
  ('Winner Tennis Vila Prudente', 'Avenida Vila Ema', '1040', 'Vila Prudente',
   'Avenida Vila Ema, 1040 - Vila Prudente, São Paulo', '1122132000', 'https://winnertennis.com.br/',
   '["aulas_proprias"]', '["saibro"]', '["coberta"]',
   '{"saibro_coberta": 2, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 0}',
   '["vestiario", "lanchonete"]', '[]', '{}'),
  -- winnertennis.com.br (e a TotalPass, no mesmo endereço): 3 quadras de saibro cobertas, lanchonete e vestiário.
  ('Winner Tennis Aeroporto', 'Rua Freire Farto', '441', 'Jabaquara', 'Rua Freire Farto, 441 - Jabaquara, São Paulo',
   '1155845753', 'https://winnertennis.com.br/', '["aulas_proprias"]', '["saibro"]', '["coberta"]',
   '{"saibro_coberta": 3, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 0}',
   '["vestiario", "lanchonete", "assinatura_fitness"]', '[]', '{}'),
  -- mastertenis.com.br: 3 quadras de saibro (Har-Tru); locação, aulas individuais e em grupo, aulas para crianças a
  -- partir de 4 anos e ranking; preço "entre em contato".
  ('Master Tênis', 'Rua Baumann', '1008', 'Vila Leopoldina', 'Rua Baumann, 1008 - Vila Leopoldina, São Paulo - 05318-000',
   '1136418900', 'https://www.mastertenis.com.br/', '["aulas_proprias", "locacao"]', '["saibro"]', '[]', '{}', '[]',
   '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "aula", "publico": "crianca", "idadeDe": 4, "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}, {"tipo": "ranking", "cobranca": "avulsa", "preco": ""}]',
   '{}'),
  -- aeroteniscongonhas.com.br: quadras de saibro iluminadas; aulas individuais e em grupo (a primeira grátis); de
  -- segunda a domingo, das 6h às 22h.
  ('Aero Tênis Congonhas', 'Rua Carlos Pinto Alves', '463', 'Jardim Aeroporto',
   'Rua Carlos Pinto Alves, 463 - Jardim Aeroporto, São Paulo', '11940075961', 'https://aeroteniscongonhas.com.br/',
   '["aulas_proprias"]', '["saibro"]', '[]', '{}', '[]',
   '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}]',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "06:00", "ate": "22:00", "fechado": false}, "domingo": {"de": "06:00", "ate": "22:00", "fechado": false}}'),
  -- playtennis.com.br (unidade Casa do Ator), Wellhub e Minha Quadra: 1 quadra de saibro coberta e 2 rápidas
  -- descobertas; vestiário, bar, loja e encordoamento; sem estacionamento próprio.
  ('PlayTennis Vila Olímpia', 'Rua Casa do Ator', '501', 'Vila Olímpia',
   'Rua Casa do Ator, 501 - Vila Olímpia, São Paulo', '1138489043',
   'https://www.playtennis.com.br/academias/casa-do-ator-vila-olimpia', '["aulas_proprias", "locacao"]',
   '["saibro", "rapida"]', '["coberta", "descoberta"]',
   '{"saibro_coberta": 1, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 2}',
   '["vestiario", "lanchonete", "loja", "assinatura_fitness"]',
   '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}, {"tipo": "ranking", "cobranca": "mensal", "preco": ""}]',
   '{}'),
  -- playtennis.com.br (unidade Nova Ipiranga): 6 quadras cobertas, 4 de saibro e 2 rápidas; vestiário, bar,
  -- lanchonete, loja, churrasqueira e estacionamento pago.
  ('PlayTennis Nova Ipiranga', 'Rua Costa Aguiar', '490', 'Ipiranga', 'Rua Costa Aguiar, 490 - Ipiranga, São Paulo',
   '11993181833', 'https://www.playtennis.com.br/academias/nova-ipiranga', '["aulas_proprias", "locacao"]',
   '["saibro", "rapida"]', '["coberta"]',
   '{"saibro_coberta": 4, "saibro_descoberta": 0, "rapida_coberta": 2, "rapida_descoberta": 0}',
   '["estacionamento_pago", "vestiario", "lanchonete", "loja"]',
   '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}, {"tipo": "ranking", "cobranca": "mensal", "preco": ""}]',
   '{}'),
  -- Volta (ver acima): Rua Baumann, 191, e o telefone (Foursquare, AcademiasBR e guia de 2026); saibro coberto.
  ('Arena Ace', 'Rua Baumann', '191', 'Vila Leopoldina', 'Rua Baumann, 191 - Vila Leopoldina, São Paulo - 05318-000',
   '11910958887', '', '[]', '["saibro"]', '["coberta"]', '{}', '["assinatura_fitness"]', '[]', '{}')
) as v(name, address, numero, bairro, endereco, telefone, site, modalidades, pisos, cobertura, quadras, amenities,
       catalogo, horario)
where not exists (
  select 1 from public.academias a where lower(btrim(a.name)) = lower(btrim(v.name))
);

-- As fichas de 04/12 que ganham o site e o telefone da própria unidade e o catálogo da rede.
update public.academias a
set telefone = coalesce(v.telefone, a.telefone),
    site = coalesce(v.site, a.site),
    amenities = coalesce(v.amenities::jsonb, a.amenities),
    quadras = coalesce(v.quadras::jsonb, a.quadras),
    modalidades = coalesce(v.modalidades::jsonb, a.modalidades),
    catalogo = coalesce(v.catalogo::jsonb, a.catalogo)
from (values
  -- playtennis.com.br/academias/ipiranga: o telefone fixo da unidade; vestiários, loja e minibar; sem estacionamento.
  ('PlayTennis Ipiranga', '1122153834', 'https://www.playtennis.com.br/academias/ipiranga',
   '["vestiario", "loja", "assinatura_fitness"]', null, '["aulas_proprias", "locacao"]',
   '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}, {"tipo": "ranking", "cobranca": "mensal", "preco": ""}]'),
  ('PlayTennis Santana', null, null, null, null, '["aulas_proprias", "locacao"]',
   '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}, {"tipo": "ranking", "cobranca": "mensal", "preco": ""}]'),
  -- O site da unidade (fasttennisradialleste.com.br) e o telefone dele.
  ('Fast Tennis Radial Leste', '11947790348', 'https://fasttennisradialleste.com.br/', null, null, null, null),
  -- Minha Quadra: a sede de 2013 tem 4 quadras de saibro cobertas e iluminadas.
  ('A Paulistana Academia de Tênis', null, null, null,
   '{"saibro_coberta": 4, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 0}', null, null)
) as v(name, telefone, site, amenities, quadras, modalidades, catalogo)
where a.name = v.name and a.source = 'custom' and a.confirmada = false;
