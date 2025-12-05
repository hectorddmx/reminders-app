defmodule ApiAsh.Repo do
  use Ecto.Repo,
    otp_app: :api_ash,
    adapter: Ecto.Adapters.Postgres
end
