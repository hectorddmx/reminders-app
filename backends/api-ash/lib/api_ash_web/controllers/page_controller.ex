defmodule ApiAshWeb.PageController do
  use ApiAshWeb, :controller

  def home(conn, _params) do
    render(conn, :home)
  end
end
