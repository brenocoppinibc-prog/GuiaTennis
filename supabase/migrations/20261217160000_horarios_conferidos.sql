-- Horários conferidos (17/12/2026, pedido do Breno: "confirme melhor os horários das academias").
--
-- Fontes lidas em 17/12: a página que a própria academia preenche na TotalPass e no Wellhub, a bio do Instagram (as
-- fichas de 07/12), o site da academia e, para os parques, as páginas da Prefeitura e da Semil. Os sites da
-- PlayTennis e da Fast Tennis não publicam horário. Regra: onde as fontes batem, o horário fica; onde divergem, fica
-- só o período em que todas dizem que está aberta (o jogador não chega com a porta fechada); com uma fonte só, vale
-- o canal da própria academia (TotalPass, como nas fichas de 17/12).
--
-- Conferidos, sem mudança: PlayTennis Santana (bio, TotalPass e Wellhub), PlayTennis Ibirapuera e Campo Belo
-- (TotalPass; o Wellhub dá um período maior), Aero Tênis Congonhas (site e TotalPass), Davis Tennis Morumbi
-- (TotalPass e Wellhub), HMG, Alver e Split Tennis SP (TotalPass), Parque Villa-Lobos (Semil: 5h30 às 19h) e Parque
-- das Bicicletas (Prefeitura: 6h às 22h).
--
-- Mudam:
--   PlayTennis Ipiranga: a bio dá até 23h; a TotalPass, até 22h. Fica 7h às 22h; fim de semana, 8h às 18h.
--   PlayTennis Aclimação: a bio dá 6h30; a TotalPass, 7h. Fica 7h às 22h; fim de semana, 8h às 18h.
--   Winner Tennis Saúde: a bio dá 6h às 23h e 6h às 18h; a TotalPass, 7h às 23h e 7h às 22h. Fica 7h às 23h; fim de
--     semana, 7h às 18h.
-- Entram (sem horário antes):
--   PlayTennis Nova Ipiranga (TotalPass, Rua Costa Aguiar, 490): 7h às 22h; fim de semana, 8h às 18h.
--   Winner Tennis Aeroporto (TotalPass, Rua Freire Farto, 441): 7h às 23h; fim de semana, 7h às 21h.
--   Winner Tennis Vila Prudente (TotalPass, Av. Vila Ema, 1040): 7h às 23h; fim de semana, 9h às 22h.
--   EZ Tennis (TotalPass: 5h à 0h; Wellhub: 6h às 23h59): 6h às 23h59, todos os dias.
--   Parque Jacintho Alberto (atas do conselho do parque, fev/2024 e abr/2026): 6h30 às 18h30, todos os dias.
--
-- Ficam sem horário: as unidades da Fast Tennis (nenhuma fonte), PlayTennis Anália Franco (TotalPass e Wellhub dão
-- outro endereço), Advantage Tennis e Open Quadra de Tênis (TotalPass e Wellhub divergem, com turnos partidos),
-- Grand Slam Tennis Academy (só o Wellhub, com sábado das 17h30 às 22h30), Master Tênis, A Paulistana, PlayTennis
-- Vila Olímpia e Parque da Juventude (só guias antigos).
--
-- Só muda a ficha da pesquisa ainda não assumida pela academia (source 'custom', sem o selo) e com o horário que a
-- pesquisa gravou (ou vazio): se alguém já editou o horário, ele fica.

update public.academias a
set horario = v.novo::jsonb
from (values
  ('PlayTennis Ipiranga',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}'),
  ('PlayTennis Aclimação',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:30", "ate": "22:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}'),
  ('Winner Tennis Saúde',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "06:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "06:00", "ate": "18:00", "fechado": false}}',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "07:00", "ate": "18:00", "fechado": false}}'),
  ('PlayTennis Nova Ipiranga', '{}',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}'),
  ('Winner Tennis Aeroporto', '{}',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "21:00", "fechado": false}, "domingo": {"de": "07:00", "ate": "21:00", "fechado": false}}'),
  ('Winner Tennis Vila Prudente', '{}',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "09:00", "ate": "22:00", "fechado": false}, "domingo": {"de": "09:00", "ate": "22:00", "fechado": false}}'),
  ('EZ Tennis', '{}',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "23:59", "fechado": false}, "sabado": {"de": "06:00", "ate": "23:59", "fechado": false}, "domingo": {"de": "06:00", "ate": "23:59", "fechado": false}}'),
  ('Parque Jacintho Alberto', '{}',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:30", "ate": "18:30", "fechado": false}, "sabado": {"de": "06:30", "ate": "18:30", "fechado": false}, "domingo": {"de": "06:30", "ate": "18:30", "fechado": false}}')
) as v(name, antes, novo)
where a.name = v.name and a.source = 'custom' and a.confirmada = false
  and (a.horario is null or a.horario = '{}'::jsonb or a.horario = v.antes::jsonb);
