-- ============================================================
-- Telefone para ligar (pedido do Breno em 01/12/2026, regra 351: "tem uma
-- academia que não tem WhatsApp, reserva só online… seria legal uma aba para
-- telefone fixo")
-- ============================================================
-- Como o "Ligar" do Perfil da Empresa no Google e do Booking: o telefone de
-- ligação da academia, fixo ou celular, só os números com o DDD (10 ou 11),
-- sem o +55. Na ficha, o botão "Ligar", em todos os planos. Só o admin
-- preenche pelo site (o WhatsApp da academia continua passando pelo código).
--   academias.telefone   o telefone para ligar, ou nulo.
-- Pode rodar de novo sem estragar nada.

alter table public.academias add column if not exists telefone text;

alter table public.academias drop constraint if exists academias_telefone_valido;
alter table public.academias add constraint academias_telefone_valido
  check (telefone is null or telefone ~ '^[1-9][1-9][0-9]{8,9}$');

grant select (telefone) on public.academias to anon, authenticated;
