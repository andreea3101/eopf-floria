from pathlib import Path
from eopf.product import EOContainer
from eopf_select_tiles.product.eo_product import SelectTilesProduct

class SelectTilesContainer(EOContainer):
    """CPM container for select_tiles product."""

    def __init__(self, name="select_tiles_container", **kwargs):
        super().__init__(name=name, **kwargs)

    def run_product(self):
        zones_file = Path(self.input_dir) / "config_zone.nc"
        ROI = "[(27.0, -7.0, 53.0, 21.0)]"  # Could also be read from CPM params

        product = SelectTilesProduct(
            zones_file=zones_file,
            ROI=ROI,
            output_dir=Path(self.output_dir)
        )
        product.run()
