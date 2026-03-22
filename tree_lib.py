class BinaryTree:
    def __init__(self, index, data):
        self.index = index
        self.data = data
        self.left = None
        self.right = None
        self.parent = None

def createNode(index, data):
    return BinaryTree(index, data)

def findInsertionPoint(root):
    if not root: return None
    queue = [root]
    while queue:
        current = queue.pop(0)
        if not current.left: return current
        if not current.right: return current
        queue.append(current.left)
        queue.append(current.right)
    return None

def findNodeByValue(root, value, isData):
    if not root: return None
    queue = [root]
    while queue:
        current = queue.pop(0)
        if isData == 2:
            if current.data == value: return current
        else:
            if current.index == value: return current
        if current.left: queue.append(current.left)
        if current.right: queue.append(current.right)

    return None

def countNodes(root):
    if not root: return 0
    return 1 + countNodes(root.left) + countNodes(root.right)

def freeTree(node):
    pass

def deleteNode(root, node):
    if not node: return
    parent = node.parent
    if parent:
        if parent.left == node: parent.left = None
        else: parent.right = None
        return root
    else:
        node.left = None
        node.right = None
        node.parent = None
        return None