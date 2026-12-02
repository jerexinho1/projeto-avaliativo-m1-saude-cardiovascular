"""
Ponto de entrada do projeto.

Uso:
    python main.py
"""

from pipeline_limpeza import PipelineLimpeza


def main():
    """Executa a pipeline completa de limpeza."""
    pipeline = PipelineLimpeza()
    pipeline.executar()


if __name__ == "__main__":
    main()
