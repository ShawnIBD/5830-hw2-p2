from web3 import Web3
from web3.providers.rpc import HTTPProvider
import requests
import json

bayc_address = "0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D"
contract_address = Web3.to_checksum_address(bayc_address)

# You will need the ABI to connect to the contract
# The file 'abi.json' has the ABI for the bored ape contract
# In general, you can get contract ABIs from etherscan
# https://api.etherscan.io/api?module=contract&action=getabi&address=0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D
with open('ape_abi.json', 'r') as f:
    abi = json.load(f)

############################
# Connect to an Ethereum node
api_url = "https://eth-mainnet.g.alchemy.com/v2/_iHyNkK24W2Na_hbKuoyk"
provider = HTTPProvider(api_url)
web3 = Web3(provider)



# Create a local Python contract object
# This lets Python call functions on existing BAYC Contract
bayc_contract = web3.eth.contract(
    address=contract_address,
    abi=abi
)



def get_ape_info(ape_id):
    assert isinstance(ape_id, int), f"{ape_id} is not an int"
    assert 0 <= ape_id, f"{ape_id} must be at least 0"
    assert 9999 >= ape_id, f"{ape_id} must be less than 10,000"
    
    data = {'owner': "", 'image': "", 'eyes': ""}

    # Reads from the Etherem blockchain and returns the current owner address of this NFT
    owner = bayc_contract.functions.ownerOf(ape_id).call()
    
    # Returns an IPFS URI pointing to the metadata Jason of this ape
    token_uri = bayc_contract.functions.tokenURI(ape_id).call()

    # Convert IPFS URI to HTTP format
    if token_uri.startswith("ipfs://"):
        ipfs_path = token_uri.replace("ipfs://", "", 1)
    else:
        ipfs_path = token_uri
    
    # Access the off-chain metadata JSON
    gateway_url = "https://gateway.pinata.cloud/ipfs/" + ipfs_path

    response = requests.get(gateway_url)
    response.raise_for_status()

    metadata = response.json()

    # Image field stored in metadata Json pointing to ape image
    image = metadata["image"]

    # Loop through the attributes and find the "Eyes"
    eyes = ""

    for attribute in metadata["attributes"]:
        if attribute["trait_type"] == "Eyes":
            eyes = attribute["value"]
    
    # Fill in returned dictionary
    data["owner"] = owner
    data["image"] = image
    data["eyes"] = eyes


    assert isinstance(data, dict), f'get_ape_info{ape_id} should return a dict'
    assert all([a in data.keys() for a in
                ['owner', 'image', 'eyes']]), f"return value should include the keys 'owner','image' and 'eyes'"
    return data
