from app import create_app

app = create_app()

if __name__ == '__main__':
    # debug=True 表示代码修改后会自动重启，方便开发
    # host='0.0.0.0' 表示允许局域网访问 (方便演示)
    app.run(debug=True, host='0.0.0.0', port=5000)