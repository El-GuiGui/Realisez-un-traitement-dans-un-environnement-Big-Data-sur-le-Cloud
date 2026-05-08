import argparse
import random
import shutil
from pathlib import Path


def sample_dataset(src_path, dst_path, n_per_class=100, seed=42):
    src = Path(src_path)
    dst = Path(dst_path)

    if not src.exists():
        raise FileNotFoundError(f"Dossier source introuvable : {src}")

    # Nettoyage du dossier destination si existant
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)

    random.seed(seed)

    classes = sorted([d for d in src.iterdir() if d.is_dir()])
    if not classes:
        raise ValueError(f"Aucun sous-dossier (classe) trouvé dans {src}")

    total_copied = 0
    for class_dir in classes:
        images = list(class_dir.glob("*.jpg"))
        if not images:
            continue

        sample_size = min(n_per_class, len(images))
        sampled = random.sample(images, sample_size)

        dst_class = dst / class_dir.name
        dst_class.mkdir(parents=True)

        for img in sampled:
            shutil.copy2(img, dst_class / img.name)

        total_copied += sample_size
        print(f"  {class_dir.name}: {sample_size}/{len(images)} copiées")

    print(f"\nTerminé : {total_copied} images sur {len(classes)} classes")
    print(f"Destination : {dst.resolve()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Sous-échantillonnage stratifié d'un dataset organisé par dossiers/classe"
    )
    parser.add_argument("--src", required=True, help="Dossier source (ex: fruits-360_100x100/Test)")
    parser.add_argument("--dst", required=True, help="Dossier destination (ex: data/sample)")
    parser.add_argument("--n", type=int, default=100, help="Nombre d'images par classe (défaut: 100)")
    parser.add_argument("--seed", type=int, default=42, help="Seed random (défaut: 42)")
    args = parser.parse_args()

    sample_dataset(args.src, args.dst, args.n, args.seed)


'''
Usage du scripts pour généré le dossier (modifié le nombre à tronquer au besoin):

python scripts/sample_dataset.py \
    --src ~/proj11/data/Test \
    --dst ~/proj11/data/sample \
    --n 100

'''