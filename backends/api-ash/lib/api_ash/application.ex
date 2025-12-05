defmodule ApiAsh.Application do
  # See https://hexdocs.pm/elixir/Application.html
  # for more information on OTP Applications
  @moduledoc false

  use Application

  @impl true
  def start(_type, _args) do
    children = [
      ApiAshWeb.Telemetry,
      ApiAsh.Repo,
      {DNSCluster, query: Application.get_env(:api_ash, :dns_cluster_query) || :ignore},
      {Phoenix.PubSub, name: ApiAsh.PubSub},
      # Start a worker by calling: ApiAsh.Worker.start_link(arg)
      # {ApiAsh.Worker, arg},
      # Start to serve requests, typically the last entry
      ApiAshWeb.Endpoint
    ]

    # See https://hexdocs.pm/elixir/Supervisor.html
    # for other strategies and supported options
    opts = [strategy: :one_for_one, name: ApiAsh.Supervisor]
    Supervisor.start_link(children, opts)
  end

  # Tell Phoenix to update the endpoint configuration
  # whenever the application is updated.
  @impl true
  def config_change(changed, _new, removed) do
    ApiAshWeb.Endpoint.config_change(changed, removed)
    :ok
  end
end
