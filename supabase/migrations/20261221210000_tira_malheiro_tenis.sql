-- Tira a Malheiro Tênis São Bernardo (21/12/2026, aviso do Breno: "Malheiro Tênis não é uma academia e sim uma equipe
-- de professores"). A ficha entrou pelo SQL 20261221120000 (ainda só no banco de teste); aqui sai, e no banco de verdade
-- as duas migrações rodam em ordem e o resultado é o mesmo. Só apaga enquanto a ficha é da pesquisa (sem o selo de
-- confirmada e sem ninguém responsável); com avaliação, contato ou outra ligação, o banco recusa e nada some por engano.
-- A Tietê Tênis (mesmo endereço, Rua Tietê, 255) segue fora até o Breno confirmar.

delete from public.academias a
where a.name = 'Malheiro Tênis São Bernardo' and a.source = 'custom' and a.confirmada = false
  and not exists (select 1 from public.academia_vinculos v where v.academia_id = a.id);
