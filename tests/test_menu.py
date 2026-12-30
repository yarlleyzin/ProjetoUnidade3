import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROGRAMA = Path(__file__).resolve().parent.parent / 'projetouni3.py'


class Menu(unittest.TestCase):
    def executar(self, *respostas):
        """Run the real program with these answers typed in, in an empty folder."""
        with tempfile.TemporaryDirectory() as pasta:
            fim = subprocess.run([sys.executable, str(PROGRAMA)], input='\n'.join(respostas) + '\n', cwd=pasta,
                                 env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}, encoding='utf-8',
                                 capture_output=True, timeout=30)
        self.assertEqual(fim.returncode, 0, fim.stderr)
        return fim.stdout

    def test_abre_e_fecha_sem_matplotlib(self):
        self.assertIn('Programa encerrado.', self.executar('0'))


if __name__ == '__main__':
    unittest.main()
