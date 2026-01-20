"""
Utilities module initialization

Available utilities:
- generate_utilization: Lane utilization data signal generation
- data_generator: Synthetic logistics data generation
- doc_generator: Documentation generation
- demo_prep: Demo preparation utilities
"""

# Import the generate_utilization function for easy access
try:
    from .generate_utilization import generate_utilization_data
except ImportError:
    pass  # Module can run standalone
