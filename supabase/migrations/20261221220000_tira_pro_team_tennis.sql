-- Tira a Pro Team Tennis (São Bernardo do Campo) (21/12/2026, aviso do Breno: "não existe mais a Pro Team Tennis"). A
-- ficha entrou pelo SQL 20261221120000 (ainda só no banco de teste); aqui sai, e no banco de verdade as duas migrações
-- rodam em ordem e o resultado é o mesmo. Só apaga enquanto a ficha é da pesquisa (sem o selo de confirmada e sem
-- ninguém responsável).

delete from public.academias a
where a.name = 'Pro Team Tennis' and a.source = 'custom' and a.confirmada = false
  and not exists (select 1 from public.academia_vinculos v where v.academia_id = a.id);
