import {Component} from "@odoo/owl";
import {_t} from "@web/core/l10n/translation";
import {usePopover} from "@web/core/popover/popover_hook";
import {registry} from "@web/core/registry";
import {formatFloat} from "@web/views/fields/formatters";
import {standardFieldProps} from "@web/views/fields/standard_field_props";

export class RentalAvailabilityPopover extends Component {
    static template = "sale_renting_lot_available.RentalAvailabilityPopover";
    static props = {
        record: Object,
        close: Function,
    };

    get data() {
        return this.props.record.data;
    }

    get available() {
        return formatFloat(this.data.available_slot_ids_count, {
            field: this.props.record.fields.available_slot_ids_count,
            trailingZeros: true,
        });
    }
}

/**
 * Show the qty that can be rented in the line rental period.
 *
 * The value is the number of free rental slots of the product. A negative
 * value means the availability is not limited by rental slots.
 */
export class RentalAvailability extends Component {
    static template = "sale_renting_lot_available.RentalAvailability";
    static props = {...standardFieldProps};

    setup() {
        this.popover = usePopover(RentalAvailabilityPopover, {position: "top"});
    }

    get available() {
        return this.props.record.data.available_slot_ids_count;
    }

    get isLimited() {
        return this.available >= 0;
    }

    get hasIssue() {
        return (
            this.isLimited && this.available < this.props.record.data.product_uom_qty
        );
    }

    get label() {
        return formatFloat(this.available, {
            field: this.props.record.fields[this.props.name],
            trailingZeros: true,
        });
    }

    showPopover(ev) {
        this.popover.open(ev.currentTarget, {record: this.props.record});
    }
}

export const rentalAvailability = {
    component: RentalAvailability,
    displayName: _t("Rental Availability"),
    supportedTypes: ["float", "integer"],
};

registry.category("fields").add("rental_availability", rentalAvailability);
