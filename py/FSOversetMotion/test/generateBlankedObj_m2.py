# Usage: kpython -n3 -t4 generateBlankedObj_m2.py
from FSDataManager import FSError, FSDataManager
from FSCGNSConverter.FSCGNSConverter import buildMeshOps
from FSOversetMotion.FSOversetMotion import FSOversetMotion, getClacInfo, getMeshKeys
import Converter.PyTree as C
import Converter.Internal as Internal
import KCore.test as Ktest

localDirIn = './INPUT/'

meshDict = {
    'background': {'meshFilename': localDirIn+'background.h5', 'meshProcessorWeight': 1.},
    'naca': {'meshFilename': localDirIn+'naca.h5', 'meshProcessorWeight': 1.},
    'cyl': {'meshFilename': localDirIn+'cylinder_large.h5', 'meshProcessorWeight': 1.}
}
blankingDict = {
    'background': ['naca','cyl'],
    'cyl': ['naca']
}

# Get clacs
meshKey, meshColor, clac, globalClac, masterClac = getClacInfo(meshDict)
meshFilename = meshDict[meshKey]['meshFilename']
meshKeyActive, meshKeyOrig = getMeshKeys(meshKey, blankingDict)

# Get orig mesh
dm = FSDataManager(globalClac)
fsmeshOrig = dm.GetMesh(meshKeyOrig, clac, True)
meshOps = buildMeshOps(meshFilename, verbose=False)
fsmeshOrig.DoOps(meshOps) or FSError.PrintAndExit()

# Initialize FSOversetMotion class for every meshKey
blankedObj = FSOversetMotion(clac=clac, globalClac=globalClac, fsmesh=fsmeshOrig, meshKey=meshKey, blankingDict=blankingDict, dim=2)

# test
t = blankedObj.pyTree        
if t is None: t = C.newPyTree(['DUMMY_%d'%meshColor])
Internal._rmNodesByName(t, '.Solver#Param')
Ktest.testT(t,globalClac.GetProcID())