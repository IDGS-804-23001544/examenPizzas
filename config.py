


class Config(object):
    SECRET_KEY ="ClaveSecreta"
    SESSION_COOKIE_SECURE=False
    
class DevelopmentConfig(Config):
    DEBUG=True
    SQLALCHEMY_DATABASE_URI='mysql+pymysql://root:root@localhost:3306/pizzas'
    SQLALCHEMY_TRACK_MODIFICATIONS=False
    
