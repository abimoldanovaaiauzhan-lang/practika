from flask import Flask, render_template, request, redirect
import json
import os
from datetime import datetime

app = Flask(__name__)

FILE_NAME = "requests.json"


def load_requests():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            return json.load(file)
    return []


def save_requests(data):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


@app.route('/')
def index():

    requests_list = load_requests()

    total = len(requests_list)

    new_count = sum(
        1 for r in requests_list
        if r.get('status') == 'Новая'
    )

    work_count = sum(
        1 for r in requests_list
        if r.get('status') == 'В работе'
    )

    closed_count = sum(
        1 for r in requests_list
        if r.get('status') == 'Закрыта'
    )

    search = request.args.get('search', '')

    filtered_requests = [
        r for r in requests_list
        if search.lower() in r.get('title', '').lower()
    ]

    return render_template(
        'index.html',
        requests=filtered_requests,
        total=total,
        new_count=new_count,
        work_count=work_count,
        closed_count=closed_count
    )


@app.route('/add', methods=['GET', 'POST'])
def add_request():

    requests_list = load_requests()

    if request.method == 'POST':

        request_data = {
            'id': len(requests_list) + 1,
            'title': request.form['title'],
            'description': request.form['description'],
            'priority': request.form['priority'],
            'date': datetime.now().strftime('%d.%m.%Y'),
            'status': 'Новая'
        }

        requests_list.append(request_data)

        save_requests(requests_list)

        return redirect('/')

    return render_template('add.html')


@app.route('/status/<int:id>')
def change_status(id):

    requests_list = load_requests()

    for req in requests_list:

        if req['id'] == id:

            if req['status'] == 'Новая':
                req['status'] = 'В работе'

            elif req['status'] == 'В работе':
                req['status'] = 'Закрыта'

    save_requests(requests_list)

    return redirect('/')


@app.route('/delete/<int:id>')
def delete_request(id):

    requests_list = load_requests()

    requests_list = [
        req for req in requests_list
        if req['id'] != id
    ]

    save_requests(requests_list)

    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)