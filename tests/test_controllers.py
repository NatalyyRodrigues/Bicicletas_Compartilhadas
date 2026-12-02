"""Guarda da checklist da prova: nenhum isinstance nem comparação com classe nos controllers."""

import ast
import pathlib

PASTA = pathlib.Path(__file__).resolve().parent.parent / "app" / "controllers"
CLASSES = {"Bicicleta", "Comum", "Eletrica", "Cargueira"}


def test_controllers_sem_isinstance_nem_if_sobre_o_tipo():
    for arquivo in PASTA.glob("*_controller.py"):
        arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Name):
                assert no.id != "isinstance", f"{arquivo.name}: usa isinstance"
            if isinstance(no, ast.Compare):
                nomes = {n.id for n in ast.walk(no) if isinstance(n, ast.Name)}
                assert not (nomes & CLASSES), f"{arquivo.name}: compara com uma classe de tipo"