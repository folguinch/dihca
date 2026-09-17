from pathlib import Path

from astropy.io import fits
import astropy.units as u
import numpy as np
import numpy.typing as npt
from scipy.ndimage import median_filter

basedir = Path('../../../results/NGC_6334_I_N/c5c8c9/per_hot_core')
fit_results = Path('../../../clean_contsub_robust1_big_mosaic/spectuner/CH3OH')
results = (basedir / 'ALMAe9_moments/'
           'CH3OH_8_-0_8_-7_-1_6_E_vt_0_width30.subcube.fits')
quantity_maps = ['N_tot.fits', 'T_ex.fits', 'v_offset.fits', 'delta_v.fits']

def hampel_filter(data: npt.ArrayLike,
                  window_size: int = 5,
                  nsigma: float = 3.0):
    """
    Hampel Filter implementation using SciPy for outlier detection.
    
    Args:
      data: Numpy array.
      window_size: Optional. Total width of the sliding window (must be an odd integer)
      nsigma: Optional. Number of standard deviations to trigger outlier classification
    """
    # Compute rolling median using SciPy
    rolling_median = median_filter(data, size=window_size, mode='reflect')
    
    # Compute Rolling Median Absolute Deviation (MAD)
    rolling_mad = median_filter(np.abs(data - rolling_median), size=window_size, mode='reflect')
    estimated_std = 1.4826 * rolling_mad
    
    # Identify threshold breaches (handle cases where estimated_std is 0)
    difference = np.abs(data - rolling_median)
    outlier_mask = difference > (nsigma * estimated_std)
    
    # Replace outliers with the local rolling median
    filtered_data = data * 1
    filtered_data[outlier_mask] = rolling_median[outlier_mask]
    
    return filtered_data, outlier_mask

# Open reference image
img = fits.open(results)[0]
data = img.data * u.Unit(img.header['BUNIT'])
rms = 1.2 * u.mJy / u.beam

# Create mask
mask = data > 5*rms
mask = np.any(mask, axis=0)
hdu = fits.PrimaryHDU(data=mask.astype(int), header=img.header)
del hdu.header['BUNIT']
hdu.writeto(basedir / 'cold_methanol_5sigma_mask.fits', overwrite=True)

# Apply mask
for qmap in quantity_maps:
    img = fits.open(fit_results / qmap)[0]
    data = img.data
    data[~mask] = float('nan')
    hdu = fits.PrimaryHDU(data=data, header=img.header)
    outimage = fit_results / qmap.replace('.fits', '_masked.fits')
    hdu.writeto(outimage, overwrite=True)

    # Filter data
    if 'N_tot' in qmap:
        filtered_data, outlier_mask = hampel_filter(np.log10(data))
        filtered_data = 10.**filtered_data
    else:
        filtered_data, outlier_mask = hampel_filter(data)
    hdu = fits.PrimaryHDU(data=filtered_data, header=img.header)
    outimage = fit_results / qmap.replace('.fits', '_masked_filtered.fits')
    hdu.writeto(outimage, overwrite=True)
    hdu = fits.PrimaryHDU(data=outlier_mask.astype(int), header=img.header)
    outimage = fit_results / qmap.replace('.fits', '_masked_filtered_mask.fits')
    hdu.writeto(outimage, overwrite=True)
