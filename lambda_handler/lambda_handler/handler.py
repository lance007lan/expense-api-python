from mangum import Mangum

from lambda_handler.main import app

handler = Mangum(app)
