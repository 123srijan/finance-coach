from werkzeug.middleware.proxy_fix import ProxyFix
from finance_coach import create_app

app = create_app()
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
