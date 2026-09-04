dir="../../../results/NGC_6334_I_N/c5c8c9/per_hot_core/ALMAe9in_pvmaps"
cd $dir
#python -m line_little_helper.pvmap_fitter --outdir "${dir}" --rms 1 mJy/beam --nsigma 5 --xrange 0.4 1.1 arcsec "${dir}/NGC_6334_I_N_ALMAe9in_offset.CH3OH_spw1.ra260.22859_dec-35.75175.PA50.fits" "${dir}/NGC_6334_I_N_ALMAe9in_offset.CH3CN_K3.ra260.22859_dec-35.75175.PA50.fits"
#python -m line_little_helper.pvmap_fitter --outdir "${dir}" --distance 1.35 kpc --rms 1 mJy/beam --nsigma 5 --xrange 0.4 1.1 arcsec "${dir}/NGC_6334_I_N_ALMAe9in_offset.CH3OH_spw1.ra260.22859_dec-35.75175.PA50.fits" "${dir}/NGC_6334_I_N_ALMAe9in_offset.CH3CN_K3.ra260.22859_dec-35.75175.PA50.fits"
python -m line_little_helper.pvmap_fitter --rms 1 mJy/beam --nsigma 5 --xrange 0.4 1.1 arcsec "NGC_6334_I_N_ALMAe9in_offset.CH3OH_spw1.ra260.22859_dec-35.75175.PA50.fits" "NGC_6334_I_N_ALMAe9in_offset.CH3CN_K3.ra260.22859_dec-35.75175.PA50.fits"
cd -

