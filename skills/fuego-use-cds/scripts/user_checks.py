import argparse
import json
import sys


def require_integer(payload, field, minimum=0):
    value = payload.get(field)
    if type(value) is not int or value < minimum or value > 2**64 - 1:
        raise ValueError(f'{field} must be an integer from {minimum} through uint64 max')
    return value


def verify_quote_height(payload):
    quoted = require_integer(payload, 'quoted_height')
    tip = require_integer(payload, 'tip_height')
    maximum_age = require_integer(payload, 'maximum_age_blocks')
    if quoted > tip or tip - quoted > maximum_age:
        raise ValueError('Quote is from a future height or older than your allowed block age')
    return tip - quoted


def assess(domain, payload):
    if not isinstance(payload, dict) or payload.get('network') not in {'mainnet', 'testnet'}:
        raise ValueError('Specify network as mainnet or testnet')
    result = {'domain': domain, 'network': payload['network'], 'status': 'inputs_checked', 'transaction_sent': False, 'live_data_verified': False}
    if domain in {'hearth', 'heat'}:
        result['quote_age_blocks'] = verify_quote_height(payload)
        result['input_atomic'] = require_integer(payload, 'input_atomic', 1)
        output = require_integer(payload, 'quoted_output_atomic', 1)
        minimum = require_integer(payload, 'minimum_output_atomic', 1)
        if minimum > output:
            raise ValueError('Minimum output exceeds quoted output')
        if payload.get('input_asset') not in {'XFG', 'HEAT'} or payload.get('output_asset') not in {'XFG', 'HEAT'} or payload['input_asset'] == payload['output_asset']:
            raise ValueError('Use distinct XFG and HEAT input/output assets')
        if domain == 'heat' and (payload['input_asset'] != 'XFG' or payload['output_asset'] != 'HEAT'):
            raise ValueError('HEAT mint uses XFG input and HEAT output')
        result.update(quoted_output_atomic=output, minimum_output_atomic=minimum, irreversible_xfg_burn=domain == 'heat', fee_atomic=require_integer(payload, 'fee_atomic'))
        if payload.get('fee_asset') not in {'XFG', 'HEAT'}:
            raise ValueError('Specify fee_asset as XFG or HEAT')
        result['fee_asset'] = payload['fee_asset']
    elif domain == 'cds':
        creation = require_integer(payload, 'creation_height')
        term = require_integer(payload, 'term_blocks', 1)
        tip = require_integer(payload, 'tip_height')
        if creation > tip or creation + term > 2**32 - 1:
            raise ValueError('Creation height is future or maturity overflows uint32')
        result.update(maturity_height=creation + term, remaining_blocks=max(0, creation + term - tip), principal_heat_atomic=require_integer(payload, 'principal_heat_atomic', 1), yield_prediction=None)
    elif domain == 'swaps':
        result['quote_age_blocks'] = verify_quote_height(payload)
        initiation = require_integer(payload, 'init_fee_xfg_atomic')
        claim = require_integer(payload, 'claim_fee_xfg_atomic')
        if initiation + claim > 2**64 - 1:
            raise ValueError('Combined XFG fee exceeds uint64')
        external_fee = require_integer(payload, 'external_network_fee_atomic')
        external_asset = payload.get('external_asset')
        if not isinstance(external_asset, str) or not external_asset.isascii() or not external_asset.isalnum() or len(external_asset) > 16:
            raise ValueError('Specify the actual external asset ticker')
        refund = require_integer(payload, 'refund_height')
        tip = require_integer(payload, 'tip_height')
        if refund <= tip:
            raise ValueError('Refund height must be after current Fuego height')
        result.update(protocol_fee_xfg_atomic=initiation + claim, external_network_fee_atomic=external_fee, external_asset=external_asset, refund_height=refund, supported_pair_verified=False)
    else:
        raise ValueError('Unknown domain')
    return result


def main():
    parser = argparse.ArgumentParser(description='Check explicit wallet inputs without sending transactions or contacting a service')
    parser.add_argument('domain', choices=['hearth', 'heat', 'cds', 'swaps'])
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(16385)
        if len(raw) > 16384:
            raise ValueError('Input exceeds 16 KB')
        result = assess(args.domain, json.loads(raw))
        print(json.dumps(result, indent=2))
    except (ValueError, TypeError, KeyError) as error:
        print(json.dumps({'error': str(error)}), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
