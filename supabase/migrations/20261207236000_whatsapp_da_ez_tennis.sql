-- O WhatsApp da EZ Tennis (07/12/2026, Breno: "todas precisam de número ou WhatsApp"). O Wellhub ("(11) 98772-2671")
-- e o TotalPass (telefone 11987722671) dão o mesmo celular; o Breno aprovou tratar celular como WhatsApp.
update public.academias
set phone = '(11) 98772-2671'
where name = 'EZ Tennis' and source = 'custom' and confirmada = false and coalesce(btrim(phone), '') = '';
