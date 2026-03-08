clipflow/
├── __init__.py
├── main.py
├── config.py
├── db/
│   ├── __init__.py
│   ├── models.py
│   ├── schema.py
│   └── storage.py
├── capture/
│   ├── __init__.py
│   ├── daemon.py
│   └── classifier.py
├── dsl/
│   ├── __init__.py
│   ├── parser.py
│   └── resolver.py
├── embedder/
│   ├── __init__.py
│   └── local.py
├── sync/
│   ├── __init__.py
│   └── service.py
├── cloud/
│   ├── __init__.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── server.py
│   │   └── deps.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── database.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── encryption.py
│   │   └── sync.py
│   └── client.py
├── cli/
│   ├── __init__.py
│   └── commands.py
├── web/
│   ├── __init__.py
│   ├── app.py
│   └── templates/
│       └── index.html
├── utils/
│   ├── __init__.py
│   └── datetime.py
├── requirements.txt
├── requirements-cloud.txt
├── requirements-dev.txt
├── config.yaml
├── README.md
└── tests/
    ├── __init__.py
    ├── test_classifier.py
    ├── test_dsl_parser.py
    ├── test_dsl_resolver.py
    ├── test_db.py
    └── test_embedder.py
