# Script bootstrap EMR :
# Exécute automatiquement sur le master et sur tous les workers lors de l'instanciation du cluster, avant le démarrage des applications Spark (via stockage de ce fichier sur un s3)


set -e
 
PYTHON=/usr/bin/python3.11
 
echo "=== Bootstrap EMR - Nettoyage et installation packages ==="
echo "Python utilisé : $($PYTHON --version)"
 

echo "--- Désinstallation des versions existantes ---"
sudo $PYTHON -m pip uninstall -y numpy pandas pyarrow tensorflow keras || true
sudo $PYTHON -m pip uninstall -y numpy pandas pyarrow tensorflow keras || true
 

sudo $PYTHON -m pip install -U pip wheel
 

echo "--- Installation numpy<2.0 (priorité absolue) ---"
sudo $PYTHON -m pip install "numpy<2.0"
 
echo "--- Installation pillow ---"
sudo $PYTHON -m pip install pillow==10.4.0
 
echo "--- Installation pyarrow (compatible numpy 1.x) ---"
sudo $PYTHON -m pip install pyarrow==15.0.2
 
echo "--- Installation pandas (compatible numpy 1.x) ---"
sudo $PYTHON -m pip install "pandas>=2.0,<2.3"
 
echo "--- Installation boto3 + s3 utils ---"
sudo $PYTHON -m pip install boto3
sudo $PYTHON -m pip install s3fs
sudo $PYTHON -m pip install fsspec
 
echo "--- Installation tensorflow 2.15.1 ---"
sudo $PYTHON -m pip install tensorflow==2.15.1
 

echo "--- Vérifications post-install ---"
 
$PYTHON -c "import numpy; print('NumPy', numpy.__version__, 'OK')"
$PYTHON -c "import pyarrow; print('PyArrow', pyarrow.__version__, 'OK')"
$PYTHON -c "import pandas; print('Pandas', pandas.__version__, 'OK')"
$PYTHON -c "from PIL import Image; print('Pillow OK')"
$PYTHON -c "import tensorflow; print('TensorFlow', tensorflow.__version__, 'OK')"
 
# Vérifications des imports
$PYTHON -c "
import numpy as np
import pandas as pd
import pyarrow as pa
import tensorflow as tf
from PIL import Image
print('All imports together OK')
print('  numpy   :', np.__version__)
print('  pandas  :', pd.__version__)
print('  pyarrow :', pa.__version__)
print('  tf      :', tf.__version__)
"
 
echo "=== Bootstrap terminé avec succès ==="