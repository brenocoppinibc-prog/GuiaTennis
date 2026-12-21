-- As quadras de saibro da Saibro 21 - Gueiros Tennis (3) e da Academia Santana Tênis (2) são descobertas (21/12/2026,
-- o Breno: "as quadras são descobertas"). Com a cobertura, entram na soma de "Busque pelo tipo de quadra" (regra 374).
-- Só nas fichas da pesquisa, ainda sem o selo de confirmada.
update public.academias a
set cobertura = '["descoberta"]'::jsonb, quadras = v.quadras::jsonb
from (values
  ('Saibro 21 - Gueiros Tennis', '{"saibro_coberta": 0, "saibro_descoberta": 3, "rapida_coberta": 0, "rapida_descoberta": 0}'),
  ('Academia Santana Tênis', '{"saibro_coberta": 0, "saibro_descoberta": 2, "rapida_coberta": 0, "rapida_descoberta": 0}')
) as v(name, quadras)
where a.name = v.name and a.confirmada = false and a.source = 'custom';
