import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import Funções as f


class Base(unittest.TestCase):
    def setUp(self):
        for lista in (f.usuarios, f.eventos, f.inscricoes, f.avaliacoes, f.usuarios_proibidos):
            lista.clear()

    def chamar(self, funcao, *args, respostas=()):
        """Call a function with scripted answers to input(); returns (result, printed text)."""
        saida = io.StringIO()
        with mock.patch('builtins.input', side_effect=list(respostas)), contextlib.redirect_stdout(saida):
            resultado = funcao(*args)
        return resultado, saida.getvalue()

    def criar_evento(self, nome='Show', ingressos=2, preco=50, criador='Admin'):
        self.chamar(f.cadastrar_evento, nome, 'Patos', '01/01/2027', ingressos, 'Teste', preco, criador)


class Cadastro(Base):
    def test_email_pede_de_novo_ate_ser_valido(self):
        email, _ = self.chamar(f.verificar_email, 'sem-arroba', respostas=['ana@teste.com'])
        self.assertEqual(email, 'ana@teste.com')

    def test_email_repetido_e_recusado(self):
        self.chamar(f.cadastrar_usuario, 'Ana', 'ana@teste.com', '1234')
        email, saida = self.chamar(f.verificar_email, 'ana@teste.com', respostas=['bia@teste.com'])
        self.assertEqual(email, 'bia@teste.com')
        self.assertIn('já pertence', saida)

    def test_senhas_precisam_ser_iguais_e_ter_quatro_caracteres(self):
        senha, _ = self.chamar(f.verificar_senhas, 'abcd', 'abce', respostas=['abc', 'abc', 'abcd', 'abcd'])
        self.assertEqual(senha, 'abcd')

    def test_menor_de_12_anos_nao_entra(self):
        permitido, _ = self.chamar(f.verificar_idade, respostas=['11', 'Leo'])
        self.assertFalse(permitido)
        self.assertEqual(f.usuarios_proibidos, [{'nome': 'Leo', 'idade': 11}])

    def test_12_anos_pode_entrar(self):
        permitido, _ = self.chamar(f.verificar_idade, respostas=['12'])
        self.assertTrue(permitido)


class Eventos(Base):
    def test_busca_ignora_maiusculas(self):
        self.criar_evento('Show')
        _, saida = self.chamar(f.buscar_evento, 'SHOW')
        self.assertIn('Evento encontrado', saida)

    def test_so_o_criador_remove(self):
        self.criar_evento(criador='Admin')
        self.chamar(f.remover_evento, 'Show', 'Outro')
        self.assertEqual(len(f.eventos), 1)
        self.chamar(f.remover_evento, 'Show', 'Admin')
        self.assertEqual(f.eventos, [])

    def test_inscricao_para_quando_os_ingressos_acabam(self):
        self.criar_evento(ingressos=1)
        self.chamar(f.participar_evento, 'Show', 'Ana')
        _, saida = self.chamar(f.participar_evento, 'Show', 'Bia')
        self.assertIn('esgotados', saida)
        self.assertEqual([i['usuario'] for i in f.inscricoes], ['Ana'])

    def test_valor_arrecadado(self):
        self.criar_evento(preco=50)
        self.chamar(f.participar_evento, 'Show', 'Ana')
        self.chamar(f.participar_evento, 'Show', 'Bia')
        _, saida = self.chamar(f.verificar_valor_arrecadado, 'Show', 'Admin')
        self.assertIn('R$100.00, Número de inscritos: 2', saida)

    def test_usuario_proibido_nao_e_adicionado(self):
        self.criar_evento()
        f.usuarios_proibidos.append({'nome': 'Leo', 'idade': 11})
        self.chamar(f.adicionar_participante, 'Show', respostas=['Leo'])
        self.assertEqual(f.inscricoes, [])


class Avaliacoes(Base):
    def test_avaliacao_nao_conta_como_inscricao(self):
        self.criar_evento(preco=50)
        self.chamar(f.participar_evento, 'Show', 'Ana')
        self.chamar(f.avaliar_evento, 'Show', 'Ana', 5)
        _, saida = self.chamar(f.verificar_valor_arrecadado, 'Show', 'Admin')
        self.assertIn('R$50.00, Número de inscritos: 1', saida)

    def test_media_com_inscritos_que_nao_avaliaram(self):
        self.criar_evento()
        self.chamar(f.participar_evento, 'Show', 'Ana')
        self.chamar(f.avaliar_evento, 'show', 'Ana', 4)
        self.chamar(f.participar_evento, 'Show', 'Bia')
        _, saida = self.chamar(f.verificar_media_avaliacao, 'SHOW')
        self.assertIn('4.00 estrelas', saida)

    def test_evento_inexistente_nao_e_avaliado(self):
        _, saida = self.chamar(f.avaliar_evento, 'Nada', 'Ana', 5)
        self.assertIn('Evento não encontrado', saida)
        self.assertEqual(f.avaliacoes, [])


class Remocao(Base):
    def test_evento_novo_com_o_mesmo_nome_comeca_vazio(self):
        self.criar_evento('Show')
        self.criar_evento('Feira')
        for nome in ('Show', 'Feira'):
            self.chamar(f.participar_evento, nome, 'Ana')
            self.chamar(f.avaliar_evento, nome, 'Ana', 1)
        self.chamar(f.remover_evento, 'Show', 'Admin')
        self.criar_evento('Show')
        self.assertEqual([i['evento'] for i in f.inscricoes], ['Feira'])
        self.assertEqual([a['evento'] for a in f.avaliacoes], ['Feira'])


class Ingressos(Base):
    def test_administrador_tambem_respeita_o_limite(self):
        self.criar_evento(ingressos=1)
        self.chamar(f.adicionar_participante, 'Show', respostas=['Ana'])
        self.assertEqual(f.eventos[0]['ingressos'], 0)
        _, saida = self.chamar(f.adicionar_participante, 'Show', respostas=['Bia'])
        self.assertIn('esgotados', saida)
        self.assertEqual([i['usuario'] for i in f.inscricoes], ['Ana'])


class Numeros(Base):
    def test_inteiro_pede_de_novo(self):
        valor, _ = self.chamar(f.ler_inteiro, 'Nota: ', 1, 5, respostas=['dez', '', '9', '4'])
        self.assertEqual(valor, 4)

    def test_preco_aceita_virgula_e_recusa_negativo(self):
        valor, _ = self.chamar(f.ler_preco, 'Preço: ', respostas=['grátis', '-1', 'nan', '10,50'])
        self.assertEqual(valor, 10.5)

    def test_idade_invalida_nao_fecha_o_programa(self):
        permitido, _ = self.chamar(f.verificar_idade, respostas=['abc', '-3', '20'])
        self.assertTrue(permitido)


class Arquivo(Base):
    def test_nomes_com_qualquer_letra_sao_salvos(self):
        self.criar_evento()
        self.chamar(f.participar_evento, 'Show', 'João Łukasz')
        antes = os.getcwd()
        with tempfile.TemporaryDirectory() as pasta:
            os.chdir(pasta)
            try:
                self.chamar(f.salvar_participantes_em_arquivo)
                texto = Path('participantes.txt').read_text(encoding='utf-8')
            finally:
                os.chdir(antes)
        self.assertEqual(texto, 'Evento: Show, Participante: João Łukasz\n')


if __name__ == '__main__':
    unittest.main()
