# Changelog

## [1.1.0-alpha](https://github.com/idaholab/CalderaFleet/compare/v1.0.0-alpha...v1.1.0-alpha) (2026-12-23)


### Features

* prorate demand charge to the simulated days of the billing period ([63278df](https://github.com/idaholab/CalderaFleet/commit/63278df869a667d557da835960d8c0d838cb94d9))


### Bug Fixes

* set CalderaFleet image labels instead of inherited OSRM ones ([7869c9b](https://github.com/idaholab/CalderaFleet/commit/7869c9bdcce59bfc779d9a0424048e97435e5ee3))

## 1.0.0-alpha (2026-12-23)


### Features

* Add mkdocs documentation for CalderaFleet ([823dae6](https://github.com/idaholab/CalderaFleet/commit/823dae6e1e551a212f5559d883ad5a24a59470c7))
* Added BESS model to CalderaFleet ([5efbe4c](https://github.com/idaholab/CalderaFleet/commit/5efbe4c7592f8e1ef34be1602017efa7ea4803e0))
* Added multipage functionality ([040f758](https://github.com/idaholab/CalderaFleet/commit/040f75848cee36ccdd58b852d96d30ab11c14455))
* Added multiple control strategies and fixed price cost calculations ([a4dc0a7](https://github.com/idaholab/CalderaFleet/commit/a4dc0a75366a4a2fa112bf16ebc6a972a5a0d3f4))
* Added station specific load profiles results ([c632b1a](https://github.com/idaholab/CalderaFleet/commit/c632b1a275fb5c9ecb4e061669cf97d53b3fa8da))
* Added validation for Supply_Equipments ([43fda23](https://github.com/idaholab/CalderaFleet/commit/43fda234c25ddf9f054fe875f1000a5767801d2f))
* Apply control strategy to power profile simulation ([0902194](https://github.com/idaholab/CalderaFleet/commit/0902194d87db5ee0a7090395fa3164767b10d313))
* UI cleanups for ICM ([451d293](https://github.com/idaholab/CalderaFleet/commit/451d2936a8ce8758f51098daa60ba2edcd36d279))
* Upload a single excel file instead of four csv file and also upload from memory instead of from disk ([bc36bbc](https://github.com/idaholab/CalderaFleet/commit/bc36bbc60f8213c497327ce74ea544113b7636f9))


### Bug Fixes

* Add copyright notice on all files ([2985fce](https://github.com/idaholab/CalderaFleet/commit/2985fcec095047449f7e3192bea0f48f21336875))
* Added link to charging strategy documentation and a short node on random seed ([e582cc4](https://github.com/idaholab/CalderaFleet/commit/e582cc4470867b17520d431dd5d3caf05d580a6b))
* Added Validation for charger types input file ([1ac3a5f](https://github.com/idaholab/CalderaFleet/commit/1ac3a5fb64b6cbc9c77b9b7ea444e08de10da69b))
* Avoid copying entire /opt from builder to runtime and only copy the lua profiles internally within runtime stage ([c05c772](https://github.com/idaholab/CalderaFleet/commit/c05c7723de36324ce00b02cab52c6a30dc0abc58))
* changed SE input file to a user understandable format ([4896842](https://github.com/idaholab/CalderaFleet/commit/48968421819832c804d342a8dc2c0baa01062d3f))
* cleanups before going public ([aa32cc3](https://github.com/idaholab/CalderaFleet/commit/aa32cc3bb7504c62b6ffa5241b2c6cab23639488))
* default charger types names are all appended with units for consistency ([f7a60cc](https://github.com/idaholab/CalderaFleet/commit/f7a60cc6a749a900de1f63d2d7299bca84f9be24))
* fixed a bug when peak crosses midnight is check ([fd9bfdc](https://github.com/idaholab/CalderaFleet/commit/fd9bfdcd2711b31374c8bf1649a7cc04779d1cf0))
* fixed couple of bugs where battery state of charge and random seed were not respected in icm. ([e12fba2](https://github.com/idaholab/CalderaFleet/commit/e12fba2c4f99b0d294eb854d98c7ae3f210e36c0))
* Improved docker build ([64283d4](https://github.com/idaholab/CalderaFleet/commit/64283d4f34f178af87483ae59cdc6d1fdfcaf14b))
* Make the leaner dockerfile as the default and old one as legacy ([7492a3d](https://github.com/idaholab/CalderaFleet/commit/7492a3da558d7c1be4b4e01ca50acefc93ccd54c))
* reject unknown charger types in route workflow sheets ([3a62b96](https://github.com/idaholab/CalderaFleet/commit/3a62b96d9dd908e9b9b4c5f7463f889299f9c0a6))
* Update ICM submodule that includes newer constructor with EV and EVSE inputs ([6ffc60e](https://github.com/idaholab/CalderaFleet/commit/6ffc60efb388f583c5a7ac056d8c532690b2f8f0))
* Update the column headers with units on the output power profile table ([452d207](https://github.com/idaholab/CalderaFleet/commit/452d207fd0c8f3b358033b150aca33dd5574e851))
* Updated CalderaBESS submodue with name change ot battery_chemistry to avoid collision with ICM ([79a0c7b](https://github.com/idaholab/CalderaFleet/commit/79a0c7b1d502f1e4f37930c248913d5b9e288ec5))
* Updated CDM submodule with compilation bug fixes on Windows ([1e38fb0](https://github.com/idaholab/CalderaFleet/commit/1e38fb0806933d870f865d1aa5ba93d0883622f1))
* updated CE file to be dwell events and added validation ([621302d](https://github.com/idaholab/CalderaFleet/commit/621302d5d857213d02eb3d31c7fadacd3df213d2))
* Updated display message for TOU peak and off peak periods ([2ac2581](https://github.com/idaholab/CalderaFleet/commit/2ac258160d223a9d6ed6e783d7ca38974cade8b2))
* updated EV types input and added validation ([ca67160](https://github.com/idaholab/CalderaFleet/commit/ca6716012e86b00a105f4e41aa9e40786232542c))
* Using new ICM constructor to pass EV and EVSE inputs as objects instead of file locations ([1192796](https://github.com/idaholab/CalderaFleet/commit/1192796edb5328a5b4eb6ec196b7f56330b28602))
* validation for right datetime passed in ([dc030ab](https://github.com/idaholab/CalderaFleet/commit/dc030abd92b7ea6a9d9b581afa539131d271fa8e))
* variable name changes to match file names ([fae19d7](https://github.com/idaholab/CalderaFleet/commit/fae19d7dd320cf1374d5f1bfd87589a5e517cae6))
