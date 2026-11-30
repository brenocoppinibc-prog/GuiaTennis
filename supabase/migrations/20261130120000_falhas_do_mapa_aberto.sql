-- 30/11/2026 (print do Breno em Admin › Falhas: "maps.mail.ru respondeu com erro 504", "Mapa aberto (Overpass)
-- respondeu com erro 502", "Sem resposta de overpass.kumi.systems"). O "O que tem por perto" chama os espelhos do
-- mapa aberto juntos e vale o primeiro que responde: desde hoje, um espelho fora do ar não vira falha (index.html,
-- ehEspelhoDoMapaAberto). Só quando nenhum responde vai uma falha, "O que tem por perto". As de antes, um espelho
-- por vez, ficam como resolvidas. Pode rodar de novo sem estragar.
update public.falhas_do_site
  set resolvida_em = now()
  where resolvida_em is null
    and (acao = 'Mapa aberto (Overpass)' or lower(acao) = 'maps.mail.ru');
