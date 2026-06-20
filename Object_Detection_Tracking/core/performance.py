import psutil
import torch
from typing import Dict, Any

class PerformanceMonitor:
    """
    Monitors CPU, RAM, and GPU/VRAM telemetry metrics.
    """
    def __init__(self) -> None:
        pass

    def get_system_usage(self) -> Dict[str, Any]:
        """
        Returns a dictionary containing host CPU, memory, and CUDA GPU usage stats.
        """
        stats = {
            "cpu_percent": psutil.cpu_percent(),
            "ram_percent": psutil.virtual_memory().percent,
            "gpu_name": "N/A",
            "gpu_vram_used_mb": 0.0,
            "gpu_vram_total_mb": 0.0,
            "gpu_vram_percent": 0.0,
            "gpu_available": False
        }

        # Check CUDA GPU usage via PyTorch
        if torch.cuda.is_available():
            stats["gpu_available"] = True
            stats["gpu_name"] = torch.cuda.get_device_name(0)
            
            # Fetch VRAM status in bytes, convert to MB
            vram_used = torch.cuda.memory_allocated(0) / (1024 ** 2)
            # PyTorch doesn't expose total GPU memory directly easily without nvml,
            # but we can get cached/reserved memory
            vram_reserved = torch.cuda.memory_reserved(0) / (1024 ** 2)
            
            stats["gpu_vram_used_mb"] = vram_used
            # Approximate total as reserved + free cache or fall back to system
            stats["gpu_vram_total_mb"] = max(vram_reserved, 4096.0) # default fallback
            stats["gpu_vram_percent"] = (vram_used / stats["gpu_vram_total_mb"]) * 100.0

        return stats
