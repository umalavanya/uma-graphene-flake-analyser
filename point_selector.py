"""
Interactive point selection
"""
import matplotlib.pyplot as plt
import cv2

class PointSelector:
    def __init__(self):
        self.points = []
    
    def onclick(self, event):
        """Handle mouse clicks on the image"""
        if event.inaxes and len(self.points) < 2:
            x, y = int(event.xdata), int(event.ydata)
            self.points.append((x, y))
            
            colors = ['yellow', 'cyan']
            labels = ['Flake', 'Substrate']
            
            event.inaxes.plot(x, y, 'o', markersize=10, 
                            color=colors[len(self.points)-1],
                            markeredgecolor='white', 
                            markeredgewidth=2)
            
            offset = 15
            event.inaxes.text(x + offset, y, labels[len(self.points)-1], 
                            color=colors[len(self.points)-1], 
                            fontsize=12, fontweight='bold')
            
            if len(self.points) == 2:
                x_coords, y_coords = zip(*self.points)
                event.inaxes.plot(x_coords, y_coords, 'r-', linewidth=2, alpha=0.7)
                event.inaxes.set_title("✓ Both points selected. Close window to continue.")
            
            plt.draw()
    
    def select_points(self, image_array):
        """Interactive point selection"""
        self.points = []
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        if len(image_array.shape) == 3:
            ax.imshow(cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB))
        else:
            ax.imshow(image_array, cmap='gray')
        
        ax.set_title("Select 2 Points:\n1. Click on flake area near edge (Yellow)\n2. Click on substrate area near edge (Cyan)")
        ax.set_xlabel("X (pixels)")
        ax.set_ylabel("Y (pixels)")
        ax.grid(True, alpha=0.3)
        
        fig.canvas.mpl_connect('button_press_event', self.onclick)
        plt.tight_layout()
        plt.show(block=True)
        
        return self.points