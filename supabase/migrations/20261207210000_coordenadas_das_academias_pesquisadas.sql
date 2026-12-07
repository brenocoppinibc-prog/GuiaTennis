-- O ponto no mapa (latitude e longitude) das academias pesquisadas em 04/12 e 07/12 (07/12/2026, pedido do Breno:
-- "faça você mesmo isso", sobre localizar as academias que apareciam a 5.681 km por não ter coordenada).
-- Fonte: o Nominatim do OpenStreetMap (o mesmo serviço que o site usa para localizar o endereço), uma busca por
-- segundo, como pede a regra de uso dele; o mapa do site já dá o crédito ao OpenStreetMap.
-- Na porta: 21 academias, pelo número da rua (a Winner Tennis Saúde, pelo ponto da própria academia no mapa,
-- a 20 m da porta), e a PlayTennis Ipiranga pelo número vizinho (55, a 10 m do 45).
-- Pela rua: 14 academias cujo número o mapa ainda não tem; fica o trecho da rua no bairro certo (a distância
-- pode errar algumas centenas de metros). Se a academia assumir a ficha, ela acerta o ponto.
-- Sem ponto: a Fast Tennis Santana (o mapa não tem a Rua Doutor José Augusto César); fica sem distância.
-- Só grava onde ainda falta a coordenada (no banco de teste o site do admin pode já ter localizado alguma).

update public.academias a
set lat = v.lat, lng = v.lng
from (values
  -- Na porta.
  ('Fast Tennis Alto de Pinheiros', -23.5440842, -46.7111898),
  ('Fast Tennis Radial Leste', -23.5379635, -46.558888),
  ('Fast Tennis Cantareira', -23.4597305, -46.615442),
  ('Fast Tennis Anália Franco', -23.5570465, -46.5782061),
  ('Fast Tennis Mooca', -23.5472229, -46.5911377),
  ('Fast Tennis Sumaré', -23.5416711, -46.6837889),
  ('Fast Tennis Vila Olímpia', -23.6005646, -46.6741185),
  ('Fast Tennis Brooklin', -23.6092515, -46.6818981),
  ('Fast Tennis Alto da Boa Vista', -23.646305, -46.7014879),
  ('Fast Tennis Moema', -23.6153099, -46.6611535),
  ('Fast Tennis Saúde', -23.6210109, -46.6325745),
  ('Fast Tennis Alto do Ipiranga', -23.6032946, -46.6195938),
  ('Open Quadra de Tênis', -23.5602597, -46.6160537),
  ('Winner Tennis Saúde', -23.6137491, -46.6297949),
  ('Winner Tennis Vila Prudente', -23.5811975, -46.5666673),
  ('Master Tênis', -23.5354302, -46.7308247),
  ('PlayTennis Vila Olímpia', -23.5991613, -46.6783917),
  ('PlayTennis Nova Ipiranga', -23.5781129, -46.6072012),
  ('Arena Ace', -23.5296642, -46.7361843),
  ('PlayTennis Anália Franco', -23.5596784, -46.5671066),
  ('PlayTennis Aclimação', -23.5767579, -46.6364194),
  -- Pelo número vizinho.
  ('PlayTennis Ipiranga', -23.5750204, -46.6138381),
  -- Pela rua (o trecho no bairro).
  ('Grand Slam Tennis Academy', -23.6474119, -46.7006724),
  ('EZ Tennis', -23.6313577, -46.5938534),
  ('PlayTennis Santana', -23.5069818, -46.6419448),
  ('VTA Villegas Tennis Academy', -23.6257137, -46.675444),
  ('Fast Tennis Interlagos', -23.7068229, -46.7132683),
  ('A Paulistana Academia de Tênis', -23.5206861, -46.7438641),
  ('Fast Tennis Lapa', -23.5118259, -46.7008217),
  ('Fast Tennis Morumbi', -23.598452, -46.7202612),
  ('Fast Tennis Cidade Jardim', -23.59689, -46.7077829),
  ('Fast Tennis Campo Belo', -23.6298001, -46.6731289),
  ('Fast Tennis Santo Amaro', -23.6576465, -46.701517),
  ('Fast Tennis Ypiranga', -23.5849378, -46.6039306),
  ('Winner Tennis Aeroporto', -23.6368677, -46.6450488),
  ('Aero Tênis Congonhas', -23.6343032, -46.6628963)
) as v(name, lat, lng)
where a.name = v.name and a.source = 'custom' and a.confirmada = false and (a.lat is null or a.lng is null);
