"""Generate h5 cube for statcont."""
from pathlib import Path

import astropy.units as u
import numpy as np
import spectuner
from radio_beam import Beams
from spectral_cube import SpectralCube

basedir = Path('../../../clean_contsub_robust1_big_mosaic')
cubes = [basedir / 'NGC6334_concat_contsub_spw0_ALMAe9.image.commonbeam.fits',
         basedir / 'NGC6334_concat_contsub_spw1_ALMAe9.image.commonbeam.fits',
         basedir / 'NGC6334_concat_contsub_spw2_ALMAe9.image.commonbeam.fits',
         basedir / 'NGC6334_concat_contsub_spw3_ALMAe9.image.commonbeam.fits']
continuum = [basedir / 'NGC6334_concat_continuum_sigmaclip_spw0_ALMAe9.image.commonbeam.fits',
             basedir / 'NGC6334_concat_continuum_sigmaclip_spw1_ALMAe9.image.commonbeam.fits',
             basedir / 'NGC6334_concat_continuum_sigmaclip_spw2_ALMAe9.image.commonbeam.fits',
             basedir / 'NGC6334_concat_continuum_sigmaclip_spw3_ALMAe9.image.commonbeam.fits']


# This is done before statcont
## 1st pass
#beams = None
#major = np.array([]) * u.arcsec
#minor = np.array([]) * u.arcsec
#bpa = np.array([]) * u.deg
#for cube in cubes:
#    cb = SpectralCube.read(cube, use_dask=True)
#    major = np.append(major, cb.beams.major)
#    minor = np.append(minor, cb.beams.minor)
#    bpa = np.append(bpa, cb.beams.pa)
#beams = Beams(major=major, minor=minor, pa=bpa)
#common_beam = beams.common_beam()
#print('Beam number:', beams.size)
#print('Common beam:', common_beam)
#
## 2nd pass
#final_cubes = []
#for cube in cubes:
#    # Open cube
#    cb = SpectralCube.read(cube, use_dask=True)
#    cb.allow_huge_operations = True
#
#    # Invert if needed
#    if '_spw0_' in cube.stem or '_spw1_' in cube.stem:
#        cb = cb[::-1,:,:]
#
#    # Convolve to common beam
#    new_cube = cb.convolve_to(common_beam)
#
#    # Save common beam cube
#    cubename = Path(cube.with_suffix('.commonbeam.fits').name)
#    final_cubes.append(cubename)
#    new_cube.write(cubename)

# Create file list
file_list = [spectuner.CubeItem(line=f'{cube}', continuum=f'{cont}')
             for cube, cont in zip(cubes, continuum)]
pipline = spectuner.CubePipeline(
    noise_factor_local=6.,
    number_cut=3,
    v_LSR=-5.1,
)

fname_cube = basedir / 'cube_big_mosaic_commonbeam.h5'
pipline.run(file_list, fname_cube)

