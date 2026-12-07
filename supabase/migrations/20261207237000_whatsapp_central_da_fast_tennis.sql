-- O WhatsApp central da Fast Tennis Brasil nas unidades sem número próprio (07/12/2026, Breno: "41 9171-5208 esse é o
-- whatsapp da fast tennis Brasil que serve para todas as unidades e pode direcionar melhor, mas ainda sim ajuda o
-- nosso cliente"). O número fica como o Breno passou (o WhatsApp da rede, de Curitiba). A mensagem do botão já começa
-- com o nome da unidade ("Olá, Fast Tennis Mooca! …"), para a central encaminhar.
-- Só grava onde a ficha ainda não tem WhatsApp: as 6 unidades com número próprio ficam com o delas.

update public.academias
set phone = '(41) 9171-5208'
where name in ('Fast Tennis Alto de Pinheiros', 'Fast Tennis Cantareira', 'Fast Tennis Santana', 'Fast Tennis Mooca',
               'Fast Tennis Lapa', 'Fast Tennis Morumbi', 'Fast Tennis Brooklin', 'Fast Tennis Campo Belo',
               'Fast Tennis Santo Amaro', 'Fast Tennis Alto da Boa Vista', 'Fast Tennis Moema', 'Fast Tennis Saúde',
               'Fast Tennis Ypiranga', 'Fast Tennis Alto do Ipiranga')
  and source = 'custom' and confirmada = false and coalesce(btrim(phone), '') = '';
