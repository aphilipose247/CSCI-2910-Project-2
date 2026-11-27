import requests
from flask import Flask, flash, redirect, render_template, request, url_for

# Flask helps create the website
# redirect and url_for helps send the person to another page
# render_template helps fill an HTML file with data and shows it
# request helps read what the user types into a form
# flash puts up a message  e.g. ("Operator deleted")

app = Flask(__name__) # this is my website
app.secret_key = "dev" 

API_URL = "http://127.0.0.1:8000/operators/" # every route is built from this url


# This function helps build a dict that the schemas would expect
# is_available is the only variable different compared to the others because it uses a checkbox trick
# if the variable is checked, then it is true, if not, false and it will not be sent

def form_to_operator(form): # this translates the HTML form that a user would fill out into API JSON
    """Turn the submitted HTML form into the JSON body that the API would expect"""
    return {
        "operator_name" : form["operator_name"],
        "real_name" : form["real_name"],
        "faction" : form["faction"],
        "nationality" : form["nationality"],
        "language" : form["language"],
        "is_available" : "is_available" in form,
        "image_of_operator" : form["image_of_operator"],
    }


# this error message helps turn any API errors into readable text
# A 409 means that an operator with that name already exists
# 422 gives vak a list of errors 

def error_message(response):
    """Make a readable message from a 409 or 422 API response."""
    detail = response.json()["detail"]
    if isinstance(detail, list):  # 422s come back as a list of field errors
        return "; ".join(f"{err['loc'][-1]}: {err['msg']}" for err in detail)
    return detail

#-----------------------------------------------------------------------------------------

# REMEMBER, a route connects a URL to a python function
# when a user vists that url, Flask runs the py func and whatever the func returns is what the user sees
# In this format I have, there are error handling incorporated into the code and if everything goes well, then the page will be able to be seen by the user

# READ ALL: table of every operator
@app.route("/") # this route leads to the index which gets all operators (index.html)
def index():
    response = requests.get(API_URL, params={"limit": 100})
    return render_template("index.html", operators=response.json())


# READ ONE: details page
@app.route("/operators/<int:operator_id>") # this route leads to an operator with a specific id ( shows detail.html)
def detail(operator_id):
    response = requests.get(f"{API_URL}{operator_id}")
    if response.status_code == 404:
        flash("Operator not found")
        return redirect(url_for("index"))
    return render_template("detail.html", operator=response.json())


# CREATE: show an empty form (GET), or send it to the API (POST)

@app.route("/operators/new", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        operator = form_to_operator(request.form)
        response = requests.post(API_URL, json=operator)
        if response.status_code == 201:
            flash(f"Created {operator['operator_name']}")
            return redirect(url_for("detail", operator_id=response.json()["id"]))
        flash(error_message(response))
        return render_template("form.html", operator=operator, title="Add Operator")
    return render_template("form.html", operator=None, title="Add Operator")


# UPDATE: show a pre-filled form (GET), or PUT the changes (POST)
@app.route("/operators/<int:operator_id>/edit", methods=["GET", "POST"])
def edit(operator_id):
    if request.method == "POST":
        operator = form_to_operator(request.form)
        response = requests.put(f"{API_URL}{operator_id}", json=operator)
        if response.status_code == 200:
            flash(f"Updated {operator['operator_name']}")
            return redirect(url_for("detail", operator_id=operator_id))
        flash(error_message(response))
        return render_template("form.html", operator=operator, title="Edit Operator")
    response = requests.get(f"{API_URL}{operator_id}")
    return render_template("form.html", operator=response.json(), title="Edit Operator")


# DELETE: send a DELETE request to the API
@app.route("/operators/<int:operator_id>/delete", methods=["POST"])
def delete(operator_id):
    response = requests.delete(f"{API_URL}{operator_id}")
    if response.status_code == 204:
        flash("Operator deleted")
    else:
        flash("Operator not found")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)