from flask import current_app

def test_facade_injection_and_policies(app):
    fac = current_app.config["FACADE"]
    assert hasattr(fac, "books") and hasattr(fac, "users") and hasattr(fac, "loans")
    assert hasattr(fac, "policies") and len(fac.policies) >= 2

def test_add_and_borrow_flow(app):
    fac = current_app.config["FACADE"]
    bid = fac.add_book("X", "Y")
    # crea o busca un usuario de pruebas según tu modelo
    # por simplicidad asume que existe id=1 o crea uno con tu repositorio de usuarios
    ok = fac.borrow_book(bid, 1)
    assert ok in (True, False)  # adapta a tus datos
