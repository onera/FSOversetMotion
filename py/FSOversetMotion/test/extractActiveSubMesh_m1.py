# Usage: kpython -n2 -t4 extractActiveSubMesh_m1.py
from FSDataManager import FSError, FSDataManager
from FSCGNSConverter.FSCGNSConverter import buildMeshOps
from FSOversetMotion.FSOversetMotion import FSOversetMotion, extractActiveSubMesh, getClacInfo, getMeshKeys
from FSPlugins.test import testH5
import KCore.test as Ktest

localDirIn = './INPUT/'

def createRibbon__(P1, P2):
    import Geom.PyTree as D
    import Transform.PyTree as T
    import Converter.PyTree as C

    a = P1
    b = (P2[0],P1[1],0)
    c = P2
    d = (P1[0],P2[1],0)

    p = D.polyline([a,b,c,d,a])
    p = C.convertArray2Tetra(p)
    T._addkplane(p, 1)
    T._contract(p, (0,0,0), (1,0,0), (0,1,0), 0.02)
    T._rotate(p, (0.,0.,0.), (1.,0.,0.), -90.)

    return p

meshDict = {
    'background': {'meshFilename': localDirIn+'background.h5', 'meshProcessorWeight': 1.},
    'naca': {'meshFilename': localDirIn+'naca.h5', 'meshProcessorWeight': 1.}
}
blankingMaskDict = {
    'naca': createRibbon__((-0.3,-0.2,0), (2.62,0.2,0))
}
blankingDict = {
    'background': ['naca']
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

# Get active mesh
fsmeshActive = dm.GetMesh(meshKeyActive, clac, True)

# Initialize FSOversetMotion class for every meshKey
blankedObj = FSOversetMotion(clac=clac, globalClac=globalClac, fsmesh=fsmeshOrig, meshKey=meshKey, blankingDict=blankingDict, dim=2)

# Update cell nature field with 0 (blanked) and 1 (active)
blankedObj.computeBlanking(blankingMaskDict)

# Remove blanked cells from active mesh
extractActiveSubMesh(dm, meshKeyOrig, meshKeyActive)

# test
testDir = Ktest.getDataFolderName()
testFile = testDir+'/extractActiveSubMesh_m1_%d.h5'%globalClac.GetProcID()
testH5(clac, blankedObj.fsmesh,
       coordsName='Coordinates',
       rtol=0., atol=1.e-10,
       reference=testFile)