-- Mais quadras em São Paulo (17/12/2026, pedido do Breno: "coloque mais quadras na cidade de sp no site").
-- Mesmas regras das pesquisas de 04/12 e 07/12: só o que bate em mais de uma fonte (site da academia, Wellhub,
-- TotalPass, guias e a Prefeitura); sem foto; publicada sem o selo de confirmada; o insert roda sem usuário e não
-- dispara código nem pedido. Desta vez já com o ponto no mapa: o pino que a própria academia marcou na TotalPass
-- (conferido no OpenStreetMap) ou, nos parques, o OpenStreetMap. O WhatsApp é o número que a academia publica como
-- WhatsApp (o Breno liberou o celular como WhatsApp em 07/12). Estacionamento só quando as fontes dizem a mesma coisa.
--
-- 4 academias:
--   PlayTennis Ibirapuera: site da rede (Rua Estado de Israel, 860, dentro da Derdic; 4 quadras rápidas descobertas
--     e iluminadas; 11 97752-0488) e a TotalPass (o mesmo endereço e o mesmo número no WhatsApp).
--   PlayTennis Campo Belo: site da rede (Rua Demóstenes, 129; 2 de saibro cobertas, 1 rápida coberta e 1 descoberta;
--     fixo 11 2359-9864; WhatsApp da rede 11 94811-8000) e o Wellhub (a mesma rua). A TotalPass dá a esquina, Rua
--     Comendador Eduardo Saccab, 172, com o pino na Rua Demóstenes. O estacionamento fica de fora (o site diz
--     gratuito; a TotalPass, pago).
--   Advantage Tennis: Wellhub e TotalPass (Rua Doutor Diogo de Faria, 1084); WhatsApp da TotalPass.
--   Davis Tennis Morumbi: Wellhub (3 quadras de saibro e o Instagram) e TotalPass (Rua Mário Gonçalves de Oliveira,
--     151, o WhatsApp e o horário).
-- 4 quadras públicas e grátis (tipo 'publica', regra 296: sem contato e sem catálogo):
--   Parque Villa-Lobos (complexo de tênis gratuito; das 5h30 às 19h): Visite São Paulo, Máquina do Esporte e guias.
--   Parque da Juventude (2 quadras de piso cimentado na área esportiva, Av. Zaki Narchi, 1309): guias da cidade.
--   Parque das Bicicletas (3 quadras reformadas em 2025; parte dos horários é do público, o resto é das aulas do
--     Instituto Rede Tênis Brasil; parque das 6h às 22h): Prefeitura (SEME) e imprensa.
--   Parque Jacintho Alberto (quadras de saibro de uso público e gratuito; Rua Talófitos, 16): Prefeitura (plano de
--     manejo e atas do conselho gestor).
-- Ficaram de fora: HMG Academia de Tênis, Alver Tênnis e Split Tennis SP (só a TotalPass), Next Champions (só o
-- Wellhub, no mesmo endereço da Advantage), Celso Tennis (sem número nem contato), Malheiro Tênis (na mesma avenida da
-- EZ Tennis, com fontes antigas que se contradizem), Q9 Tennis (Guarulhos) e os Centros Esportivos da Prefeitura (as páginas
-- não dizem se a quadra de tênis é de uso livre).

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, como_usar, source, status, plano,
  confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, 'São Paulo', v.endereco, v.lat, v.lng, v.phone, v.telefone,
  v.instagram, v.site, v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, v.quadras::jsonb,
  v.amenities::jsonb, v.catalogo::jsonb, v.horario::jsonb, v.como_usar, 'custom', 'published', 'basico', false,
  v.tipo
from (values
  ('PlayTennis Ibirapuera', 'Rua Estado de Israel', '860', 'Vila Clementino',
   'Rua Estado de Israel, 860 - Vila Clementino, São Paulo - 04022-002', -23.5939577, -46.6481101,
   '(11) 97752-0488', null, '', 'https://www.playtennis.com.br/academias/ibirapuera',
   '["aulas_proprias", "locacao"]', '["rapida"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 4}',
   '["vestiario", "lanchonete", "acessibilidade", "assinatura_fitness"]',
   '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}, {"tipo": "ranking", "cobranca": "mensal", "preco": ""}]',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}',
   null, 'academia'),
  ('PlayTennis Campo Belo', 'Rua Demóstenes', '129', 'Campo Belo',
   'Rua Demóstenes, 129 - Campo Belo, São Paulo - 04614-010', -23.6137604, -46.6770888,
   '(11) 94811-8000', '1123599864', '', 'https://www.playtennis.com.br/academias/campo-belo',
   '["aulas_proprias", "locacao"]', '["saibro", "rapida"]', '["coberta", "descoberta"]',
   '{"saibro_coberta": 2, "saibro_descoberta": 0, "rapida_coberta": 1, "rapida_descoberta": 1}',
   '["vestiario", "lanchonete", "loja", "assinatura_fitness"]',
   '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}, {"tipo": "ranking", "cobranca": "mensal", "preco": ""}]',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}',
   null, 'academia'),
  ('Advantage Tennis', 'Rua Doutor Diogo de Faria', '1084', 'Vila Clementino',
   'Rua Doutor Diogo de Faria, 1084 - Vila Clementino, São Paulo - 04037-003', -23.59535, -46.6472388,
   '(11) 98856-0899', null, '', '',
   '["aulas_proprias"]', '[]', '[]', '{}', '["vestiario", "assinatura_fitness"]', '[]', '{}',
   null, 'academia'),
  ('Davis Tennis Morumbi', 'Rua Mário Gonçalves de Oliveira', '151', 'Fazenda Morumbi',
   'Rua Mário Gonçalves de Oliveira, 151 - Fazenda Morumbi, São Paulo - 05656-030', -23.6127831, -46.71548,
   '(11) 93208-8656', null, '@davistennismorumbi', '',
   '[]', '["saibro"]', '[]', '{}', '["vestiario", "wifi", "assinatura_fitness"]', '[]',
   '{"modo": "dia", "nota": "", "seg": {"de": "06:00", "ate": "22:00", "fechado": false}, "ter": {"de": "06:00", "ate": "22:00", "fechado": false}, "qua": {"de": "06:00", "ate": "22:00", "fechado": false}, "qui": {"de": "06:00", "ate": "22:00", "fechado": false}, "sex": {"de": "06:00", "ate": "21:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "17:00", "fechado": false}, "domingo": {"de": "07:00", "ate": "16:00", "fechado": false}}',
   null, 'academia'),
  ('Parque Villa-Lobos', 'Avenida Professor Fonseca Rodrigues', '2001', 'Alto de Pinheiros',
   'Avenida Professor Fonseca Rodrigues, 2001 - Alto de Pinheiros, São Paulo', -23.5462839, -46.7237281,
   '', null, '', '', '[]', '[]', '[]', '{}', '[]', '[]',
   '{"modo": "igual", "nota": "", "semana": {"de": "05:30", "ate": "19:00", "fechado": false}, "sabado": {"de": "05:30", "ate": "19:00", "fechado": false}, "domingo": {"de": "05:30", "ate": "19:00", "fechado": false}}',
   'O complexo de tênis do parque é de uso gratuito: leve sua raquete e as bolas. Em dia de evento, o horário pode mudar.',
   'publica'),
  ('Parque da Juventude', 'Avenida Zaki Narchi', '1309', 'Santana',
   'Avenida Zaki Narchi, 1309 - Santana, São Paulo', -23.5116226, -46.6232365,
   '', null, '', '', '[]', '["rapida"]', '[]', '{}', '[]', '[]', '{}',
   'São 2 quadras de piso cimentado, na área esportiva do parque, na Av. Zaki Narchi, 1309. O uso é gratuito.',
   'publica'),
  ('Parque das Bicicletas', 'Alameda Iraé', '35', 'Moema',
   'Alameda Iraé, 35 - Moema, São Paulo', -23.5996245, -46.6571653,
   '', null, '', '', '[]', '[]', '[]', '{}', '[]', '[]',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "06:00", "ate": "22:00", "fechado": false}, "domingo": {"de": "06:00", "ate": "22:00", "fechado": false}}',
   'São 3 quadras. Parte dos horários é livre para o público; nos outros há aulas do Instituto Rede Tênis Brasil. Confira na administração do parque.',
   'publica'),
  ('Parque Jacintho Alberto', 'Rua Talófitos', '16', 'Pirituba',
   'Rua Talófitos, 16 - Jardim Cidade Pirituba, São Paulo - 02945-170', -23.4795337, -46.7277294,
   '', null, '', '', '[]', '["saibro"]', '[]', '{}', '[]', '[]', '{}',
   'Quadras de saibro de uso gratuito. Siga as regras da administração do parque.',
   'publica')
) as v(name, address, numero, bairro, endereco, lat, lng, phone, telefone, instagram, site, modalidades, pisos,
       cobertura, quadras, amenities, catalogo, horario, como_usar, tipo)
where not exists (
  select 1 from public.academias a where lower(btrim(a.name)) = lower(btrim(v.name))
);
