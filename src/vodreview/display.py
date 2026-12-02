import cv2
import matplotlib.pyplot as plt


def _draw(ax, img, title=None):
    """Draw one image on a matplotlib axis."""
    if img.ndim == 2:
        ax.imshow(img, cmap="gray")
    else:
        ax.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    if title:
        ax.set_title(title)
    ax.axis("off")

def show(img, title=None):
    """Display one image (BGR color or grayscale mask)."""
    show_row([img], [title])
    
def show_row(images, titles=None):
    """Display several images side by side."""
    if not images:
        raise ValueError("[show_row]: images list is empty")
    titles = titles or [None] * len(images)
    fig, axes = plt.subplots(1, len(images), figsize=(4 * len(images), 3), squeeze=False)
    for ax, img, title in zip(axes[0], images, titles):
        _draw(ax, img, title)
    plt.show()
