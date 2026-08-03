"""Run spectuner pixel-by-pixel fitting."""
from pathlib import Path

import spectuner
from spectral_cube import SpectralCube

# Filenames
basedir = Path('../../../clean_contsub_robust1_big_mosaic')
fname_cube = basedir / 'cube_big_mosaic_commonbeam.h5'
save_name = basedir / 'fitting_results_ch3cn.h5'
save_dir = basedir / 'spectuner'
save_dir.mkdir(exist_ok=True)

# Configuration
config = spectuner.load_default_config()

# Set the path to the spectroscopic database
fname_db ='/home/folguin/programming/ancillary_files/cdms_sqlite__official-version__2024-01-01.db'
config.set_fname_db(fname_db)

# Set information for inference
config.set_inference_model(
    ckpt='/home/folguin/programming/ancillary_files/ckpt_89M_base.pt',
    device='cuda:0',
    batch_size=64
)

# Set the species to fit
species = ['CH3OH;v=0;']
#species = ["CH3CN;v=0;", "C-13-H3CN;v=0;"]
config.set_pixel_by_pixel_fitting(
    species=species,
    loss_fn='chi2',
    need_spectra=True
)

# Run
spectuner.fit_pixel_by_pixel(config, fname_cube, save_name)

# Export results maps
cube_mgr = spectuner.HDFCubeManager(fname_cube)
cube_mgr.pred_data_to_fits(save_name, save_dir, add_v_LSR=True, overwrite=True)


# Preprocess is done in Mac
#cubes = [Path('NGC6334_concat_contsub_spw0_sorted.image.fits'),
#         Path('NGC6334_concat_contsub_spw1_sorted.image.fits'),
#         Path('../../clean_contsub_robust1_small/NGC6334_concat_contsub_spw2.image.fits'),
#         Path('../../clean_contsub_robust1_small/NGC6334_concat_contsub_spw3.image.fits')]
#
#for cube in cubes:
#    common = Path(cube.with_suffix('.commonbeam.fits').name)
#    print(common)
#    if common.exists():
#        continue
#    cb = SpectralCube.read(cube, use_dask=True)
#    cb.allow_huge_operations = True
#    common_beam = cb.beams.common_beam()
#    new_cube = cb.convolve_to(common_beam)
#    new_cube.write(common)
#
#file_list = [
#    spectuner.CubeItem(
#        line='NGC6334_concat_contsub_spw0_sorted.image.commonbeam.fits',
#        continuum='../../clean_contsub_robust1_small/NGC6334_concat_continuum_spw0.image.fits',
#    ),
#    spectuner.CubeItem(
#        line='NGC6334_concat_contsub_spw1_sorted.image.commonbeam.fits',
#        continuum='../../clean_contsub_robust1_small/NGC6334_concat_continuum_spw1.image.fits',
#    ),
#    spectuner.CubeItem(
#        line='NGC6334_concat_contsub_spw2.image.commonbeam.fits',
#        continuum='../../clean_contsub_robust1_small/NGC6334_concat_continuum_spw2.image.fits',
#    ),
#    spectuner.CubeItem(
#        line='NGC6334_concat_contsub_spw3.image.commonbeam.fits',
#        continuum='../../clean_contsub_robust1_small/NGC6334_concat_continuum_spw3.image.fits',
#    ),
#]
#
#fname_cube = Path('cube.h5')
#if not fname_cube.exists():
#    pipline = spectuner.CubePipeline(
#        noise_factor_local=6.,
#        number_cut=3,
#        v_LSR=-7.2,
#    )
#
#    pipline.run(file_list, fname_cube)

