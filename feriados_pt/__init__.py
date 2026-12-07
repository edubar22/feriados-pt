"""feriados-pt: feriados nacionais, regionais e dos 308 concelhos de Portugal."""
from .core import (Feriado, Municipio, data_da_regra, feriados, municipio,
                   municipios, nacionais, pascoa, pontes, regionais)

__all__ = ["Feriado", "Municipio", "data_da_regra", "feriados", "municipio",
           "municipios", "nacionais", "pascoa", "pontes", "regionais"]
__version__ = "0.2.0"
