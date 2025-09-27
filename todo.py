from datetime import datetime, date
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Date, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()
engine = create_engine("sqlite:///tarefas.db")
Session = sessionmaker(bind=engine)

# ---------------------------
# Modelos
# ---------------------------
class Categoria(Base):
    __tablename__ = "categorias"
    id = Column(Integer, primary_key=True)
    nome = Column(String, unique=True)

    tarefas = relationship("Tarefa", back_populates="categoria")

class Tarefa(Base):
    __tablename__ = "tarefas"
    id = Column(Integer, primary_key=True)
    titulo = Column(String, nullable=False)
    descricao = Column(String)
    prioridade = Column(Integer, default=2)  # 1=Alta, 2=Média, 3=Baixa
    concluida = Column(Boolean, default=False)
    data_criacao = Column(DateTime, default=datetime.now)
    data_vencimento = Column(Date)

    categoria_id = Column(Integer, ForeignKey("categorias.id"))
    categoria = relationship("Categoria", back_populates="tarefas")

Base.metadata.create_all(engine)

# ---------------------------
# Funções
# ---------------------------
def adicionar_tarefa(session):
    titulo = input("Título: ")
    descricao = input("Descrição: ")
    try:
        prioridade = int(input("Prioridade (1=Alta, 2=Média, 3=Baixa): ") or 2)
    except ValueError:
        prioridade = 2

    venc = input("Data de vencimento (YYYY-MM-DD, opcional): ")
    data_venc = datetime.strptime(venc, "%Y-%m-%d").date() if venc else None

    # Categoria
    cat_nome = input("Categoria (opcional): ")
    categoria = None
    if cat_nome:
        categoria = session.query(Categoria).filter_by(nome=cat_nome).first()
        if not categoria:
            criar = input(f"Categoria '{cat_nome}' não existe. Criar? (s/n): ").lower()
            if criar == "s":
                categoria = Categoria(nome=cat_nome)
                session.add(categoria)

    tarefa = Tarefa(
        titulo=titulo,
        descricao=descricao,
        prioridade=prioridade,
        data_vencimento=data_venc,
        categoria=categoria
    )
    session.add(tarefa)
    session.commit()
    print("Tarefa adicionada com sucesso!\n")

def listar_tarefas(session):
    print("\nTarefas:")
    tarefas = session.query(Tarefa).all()
    if not tarefas:
        print("Nenhuma tarefa encontrada.\n")
        return

    mapa_prioridade = {1: "Alta", 2: "Média", 3: "Baixa"}

    for t in tarefas:
        status = "Concluída" if t.concluida else "Aberta"
        cat = t.categoria.nome if t.categoria else "—"
        atraso = ""
        if t.data_vencimento and not t.concluida and t.data_vencimento < date.today():
            atraso = " (ATRASADA!)"
        print(
            f"[{t.id}] {t.titulo} | {status} | Pri:{mapa_prioridade.get(t.prioridade, 'N/A')} "
            f"| Cat:{cat} | Venc:{t.data_vencimento}{atraso}"
        )
    print()

def concluir_tarefa(session):
    try:
        tid = int(input("ID da tarefa para concluir: "))
    except ValueError:
        print("ID inválido.\n")
        return

    tarefa = session.get(Tarefa, tid)
    if tarefa:
        tarefa.concluida = True
        session.commit()
        print("Tarefa concluída!\n")
    else:
        print("Tarefa não encontrada.\n")

def excluir_tarefa(session):
    try:
        tid = int(input("ID da tarefa para excluir: "))
    except ValueError:
        print("ID inválido.\n")
        return

    tarefa = session.get(Tarefa, tid)
    if tarefa:
        session.delete(tarefa)
        session.commit()
        print("Tarefa excluída!\n")
    else:
        print("Tarefa não encontrada.\n")

# ---------------------------
# Menu principal
# ---------------------------
def menu():
    session = Session()
    while True:
        print("=== Gerenciador de Tarefas ===")
        print("1. Adicionar tarefa")
        print("2. Listar tarefas")
        print("3. Concluir tarefa")
        print("4. Excluir tarefa")
        print("0. Sair")
        opc = input("Escolha: ")
        if opc == "1":
            adicionar_tarefa(session)
        elif opc == "2":
            listar_tarefas(session)
        elif opc == "3":
            concluir_tarefa(session)
        elif opc == "4":
            excluir_tarefa(session)
        elif opc == "0":
            break
        else:
            print("Opção inválida.\n")

if __name__ == "__main__":
    menu()
