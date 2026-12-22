# Usage: kpython -n3 -t4 generateBlankingMask_m2.py
from FSDataManager import FSError, FSDataManager
from FSCGNSConverter.FSCGNSConverter import buildMeshOps
from FSOversetMotion.FSOversetMotion import generateBlankingMask, getClacInfo
import KCore.test as Ktest

localDirIn = './INPUT/'

meshDict = {
    'background': {'meshFilename': localDirIn+'background.h5', 'meshProcessorWeight': 1.},
    'naca': {'meshFilename': localDirIn+'naca.h5', 'meshProcessorWeight': 1.},
    'cyl': {'meshFilename': localDirIn+'cylinder_small.h5', 'meshProcessorWeight': 1.}
}
offsetDict = {
    'naca': 0.2,
    'cyl': 0.05
}

# Get clacs
meshKey, meshColor, clac, globalClac, masterClac = getClacInfo(meshDict)
meshFilename = meshDict[meshKey]['meshFilename']

# Get orig mesh
dm = FSDataManager(globalClac)
fsmeshOrig = dm.GetMesh(meshKey, clac, True)
meshOps = buildMeshOps(meshFilename, verbose=False)
fsmeshOrig.DoOps(meshOps) or FSError.PrintAndExit()

# Automatically generate blankingMaskDict from offsetDict - offset from BCWall
blankingMaskDict1 = generateBlankingMask(
    clac=clac, globalClac=globalClac, fsmesh=fsmeshOrig,
    offsetDict=offsetDict,
    meshKey=meshKey,
    offsetFromBC='BCWall',
    dim=2,
    check=False)

# Automatically generate blankingMaskDict from offsetDict - offset from BCOverset
blankingMaskDict2 = generateBlankingMask(
    clac=clac, globalClac=globalClac, fsmesh=fsmeshOrig,
    offsetDict=offsetDict,
    meshKey=meshKey,
    offsetFromBC='BCOverset',
    dim=2,
    check=False)

# test
if globalClac.GetProcID() == 0:
    for pos, meshKeyLocal in enumerate(blankingMaskDict1): Ktest.testT(blankingMaskDict1[meshKeyLocal],pos+1)
    for pos, meshKeyLocal in enumerate(blankingMaskDict2): Ktest.testT(blankingMaskDict2[meshKeyLocal],pos+11)
