import os
print("hello world")

import matplotlib.pyplot as plt
from skimage.io import imread
from torchange.models.segment_any_change import AnyChange, show_change_masks

# initialize AnyChange  
m = AnyChange('vit_h', sam_checkpoint='./data/checkpoints/sam_vit_h_4b8939.pth')
# customize the hyperparameters of SAM's mask generator
m.make_mask_generator(
    points_per_side=32,
    stability_score_thresh=0.95,
)
# customize your AnyChange's hyperparameters
m.set_hyperparameters(
    change_confidence_threshold=145,
    use_normalized_feature=True,
    bitemporal_match=True,
)

img1 = imread('https://raw.githubusercontent.com/Z-Zheng/pytorch-change-models/main/demo_images/t1_img.png')
img2 = imread('https://raw.githubusercontent.com/Z-Zheng/pytorch-change-models/main/demo_images/t2_img.png')

changemasks, _, _ = m.forward(img1, img2) # automatic mode
fig, axes = show_change_masks(img1, img2, changemasks)

plt.show()