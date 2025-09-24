from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Boolean
from sqlalchemy.sql.expression import func
app = Flask(__name__)

# CREATE DB
class Base(DeclarativeBase):
    pass
# Connect to Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cafes.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)


# Cafe TABLE Configuration
class Cafe(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    map_url: Mapped[str] = mapped_column(String(500), nullable=False)
    img_url: Mapped[str] = mapped_column(String(500), nullable=False)
    location: Mapped[str] = mapped_column(String(250), nullable=False)
    seats: Mapped[str] = mapped_column(String(250), nullable=False)
    has_toilet: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_wifi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_sockets: Mapped[bool] = mapped_column(Boolean, nullable=False)
    can_take_calls: Mapped[bool] = mapped_column(Boolean, nullable=False)
    coffee_price: Mapped[str] = mapped_column(String(250), nullable=True)
    
    def to_dict(self):
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}
    
    def split_row(self):
        return [self.to_dict(row) for row in self]


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/random")
def random():
    random_cafe = db.session.execute(db.select(Cafe).order_by(func.random())).scalars().first()
    return jsonify(cafe=random_cafe.to_dict())

# HTTP GET - Read Record
@app.route("/all")
def all():
    all_cafe = db.session.execute(db.select(Cafe).order_by(Cafe.id)).scalars().all()
    return jsonify(cafes=[cafe.to_dict() for cafe in all_cafe])

@app.route("/search")
def search():
    location = request.args.get("loc")
    search_cafe = db.session.execute(db.select(Cafe).where(Cafe.location==location)).scalars().all()
    if search_cafe:
        return jsonify(cafes=[cafe.to_dict() for cafe in search_cafe])
    else:
        return jsonify(errors={"Not Found":"Try Again Mate."})


@app.route("/add", methods=["POST"])
def post_new_cafe():
    new_cafe = Cafe(
        name=request.form.get("name"),
        map_url=request.form.get("map_url"),
        img_url=request.form.get("img_url"),
        location=request.form.get("location"),
        has_sockets=bool(request.form.get("sockets")),
        has_toilet=bool(request.form.get("toilet")),
        has_wifi=bool(request.form.get("wifi")),
        can_take_calls=bool(request.form.get("calls")),
        seats=request.form.get("seats"),
        coffee_price=request.form.get("coffee_price"),
    )
    db.session.add(new_cafe)
    db.session.commit()
    return jsonify(response={"success": "Successfully added the new cafe."})
    
@app.route("/update/<cafe_id>", methods=['PATCH'])
def patch(cafe_id):
    new_price = request.args.get("new_price")
    print(new_price)
    try:
        update_cafe = db.session.execute(db.select(Cafe).where(Cafe.id==cafe_id)).scalar()
        if update_cafe:
            update_cafe.coffee_price = new_price
            db.session.commit()
            return jsonify(response={"success": "Successfully added the new cafe."}), 200
    except AttributeError:
        return jsonify(error={"Not Found": "ERRORR SAD INNIT"}), 404

@app.route("/delete/<cafe_id>", methods=["DELETE"])
def delete(cafe_id):
    del_cafe = db.session.get(Cafe,cafe_id)
    api_key = request.args.get("api_key")
    if api_key == "TOPSECRETKEY":
        if del_cafe:
            db.session.delete(del_cafe)
            db.session.commit()
            return jsonify(response={"success": "Successfully added the new cafe."}), 200
        else:
            return jsonify(error={"Not Found": " SAD INNIT"}), 404
    else:
        return jsonify(error={"Not ALLOWED": "FORBIDDEN SAD INNIT"}), 403
        

    

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
